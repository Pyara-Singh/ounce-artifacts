"""Follow-up diagnostic (rule.md, only if shots differ): for each differing
shot, the minimum matching weight with the observable flipped and not flipped.

usage: tie.py DATA_DIR EMU_STDOUT [MAX_SHOTS_PER_EXPERIMENT]

Method: take PyMatching's own matching graph for the DEM. Give every detector a
potential phi so that each detector-detector edge flips the observable exactly
when phi differs across it (checked). Boundary edges with a net flip are then
re-attached to one extra node B; firing B or not fixes the parity of the
correction, so one ordinary matching run gives the minimum weight of each class.
Weights are re-added in floating point from the edges actually used.
"""
import base64
import collections
import os
import sys

import numpy as np
import pymatching
import stim

import analyze


def class_solver(dem):
    m = pymatching.Matching.from_detector_error_model(dem)
    n = dem.num_detectors
    edges = m.edges()
    adj = collections.defaultdict(list)
    for u, v, a in edges:
        if v is not None:
            f = 1 if 0 in a["fault_ids"] else 0
            adj[u].append((v, f))
            adj[v].append((u, f))
    phi = np.full(n, -1, dtype=np.int8)
    for s in range(n):
        if phi[s] >= 0:
            continue
        phi[s] = 0
        stack = [s]
        while stack:
            u = stack.pop()
            for v, f in adj[u]:
                if phi[v] < 0:
                    phi[v] = phi[u] ^ f
                    stack.append(v)
                elif phi[v] != phi[u] ^ f:
                    raise ValueError("observable parity is not a potential on interior edges")
    g = pymatching.Matching()
    weight = {}
    for u, v, a in edges:
        w = a["weight"]
        if v is None:
            f = (1 if 0 in a["fault_ids"] else 0) ^ int(phi[u])
            v2 = n if f else None
        else:
            v2 = v
        if v2 is None:
            g.add_boundary_edge(u, weight=w)
            weight[(u, -1)] = w
        else:
            g.add_edge(u, v2, weight=w)
            weight[(min(u, v2), max(u, v2))] = w

    def solve(det_bits, flip):
        syn = np.zeros(g.num_detectors, dtype=np.uint8)
        syn[:n] = det_bits
        if g.num_detectors > n:
            syn[n] = flip ^ (int(det_bits[phi == 1].sum()) & 1)
        used = g.decode_to_edges_array(syn)
        total = 0.0
        for a, b in used.tolist():
            if a < 0 or b < 0:
                total += weight[(max(a, b), -1)]
            else:
                total += weight[(min(a, b), max(a, b))]
        return total

    return m, solve


def main():
    data_dir, stdout_path = sys.argv[1:3]
    limit = int(sys.argv[3]) if len(sys.argv) > 3 else 10 ** 9
    preds = {}
    with open(stdout_path) as f:
        for line in f:
            if line.startswith("PRED\t"):
                _, name, b64 = line.rstrip("\n").split("\t")
                preds[name] = np.frombuffer(base64.b64decode(b64), dtype=np.uint8)
    count = collections.Counter()
    deltas = []
    for name, packed in preds.items():
        d = os.path.join(data_dir, name)
        pub = analyze.read01(os.path.join(d, "obs_flips_predicted_by_pymatching.01"))
        mine = np.unpackbits(packed, count=pub.size, bitorder="little")
        idx = np.flatnonzero(mine != pub)
        if not idx.size:
            continue
        dem = stim.DetectorErrorModel.from_file(os.path.join(d, "circuit_detector_error_model.dem"))
        dets = stim.read_shot_data_file(path=os.path.join(d, "detection_events.b8"), format="b8",
                                        num_detectors=dem.num_detectors, bit_packed=False)
        _, solve = class_solver(dem)
        for i in idx[:limit]:
            w_mine = solve(dets[i], int(mine[i]))
            w_pub = solve(dets[i], int(pub[i]))
            delta = w_pub - w_mine
            deltas.append(delta)
            if abs(delta) < 1e-9:
                kind = "exact_tie"
            elif abs(delta) < 1e-3:
                kind = "near_tie(<1e-3)"
            elif delta > 0:
                kind = "published_class_is_heavier"
            else:
                kind = "mine_is_heavier"
            count[kind] += 1
    print("shots examined", len(deltas))
    for k in sorted(count):
        print(k, count[k])
    if deltas:
        q = np.quantile(np.array(deltas), [0, 0.1, 0.5, 0.9, 1])
        print("w(published class) - w(my class): min %.6g p10 %.6g median %.6g p90 %.6g max %.6g" % tuple(q))


if __name__ == "__main__":
    main()

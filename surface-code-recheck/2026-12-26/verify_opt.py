"""Independent check of the diagnostic (no PyMatching solver for the optimum):
exact minimum-weight correction via shortest paths + networkx blossom, compared
with the weights tie.py derives, on a fixed sample of differing shots.

usage: verify_opt.py DATA_DIR EMU_STDOUT PER_EXPERIMENT EXPERIMENT...
"""
import base64
import os
import sys

import networkx as nx
import numpy as np
import stim
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import dijkstra

import analyze
import tie

data_dir, stdout_path, k = sys.argv[1], sys.argv[2], int(sys.argv[3])
preds = {}
for line in open(stdout_path):
    if line.startswith("PRED\t"):
        _, name, b64 = line.rstrip("\n").split("\t")
        preds[name] = np.frombuffer(base64.b64decode(b64), dtype=np.uint8)
for name in sys.argv[4:]:
    d = os.path.join(data_dir, name)
    dem = stim.DetectorErrorModel.from_file(os.path.join(d, "circuit_detector_error_model.dem"))
    dets = stim.read_shot_data_file(path=os.path.join(d, "detection_events.b8"), format="b8",
                                    num_detectors=dem.num_detectors, bit_packed=False)
    pub = analyze.read01(os.path.join(d, "obs_flips_predicted_by_pymatching.01"))
    mine = np.unpackbits(preds[name], count=pub.size, bitorder="little")
    m, solve = tie.class_solver(dem)
    n = dem.num_detectors
    u_, v_, w_ = [], [], []
    for u, v, a in m.edges():
        u_.append(u)
        v_.append(n if v is None else v)
        w_.append(a["weight"])
    assert min(w_) > 0
    g = csr_matrix((w_, (u_, v_)), shape=(n + 1, n + 1))
    idx = np.flatnonzero(mine != pub)[:k]
    worst_gap, pub_excess = 0.0, []
    for i in idx:
        t = list(np.flatnonzero(dets[i]))
        if len(t) % 2:
            t.append(n)
        dist = dijkstra(g, directed=False, indices=t)[:, t]
        kg = nx.Graph()
        kg.add_weighted_edges_from((a, b, dist[a, b]) for a in range(len(t)) for b in range(a + 1, len(t))
                                   if np.isfinite(dist[a, b]))
        match = nx.min_weight_matching(kg)
        assert 2 * len(match) == len(t)
        opt = sum(dist[a, b] for a, b in match)
        w_mine, w_pub = solve(dets[i], int(mine[i])), solve(dets[i], int(pub[i]))
        worst_gap = max(worst_gap, abs(w_mine - opt))
        pub_excess.append(w_pub - opt)
    print(f"{name}: shots {len(idx)}; max |w(my class) - exact optimum| = {worst_gap:.2e}; "
          f"w(published class) - exact optimum: min {min(pub_excess):.4f} max {max(pub_excess):.4f}")

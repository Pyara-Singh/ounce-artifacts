"""Guest program, EXTRA (outside rule.md, needs no decoding): logical error per
cycle over ALL 130 surface-code experiments from the archive's published
predictions, fitted as in rule.md item 3, next to the paper's numbers.

usage: paper_check.py DATA_DIR EXPERIMENT_LIST
"""
import os
import sys

import analyze

FILES = {"pym": "pymatching", "corr": "correlated_matching",
         "bm": "belief_matching", "tn": "tensor_network_contraction"}

data_dir, list_path = sys.argv[1:3]
with open(list_path) as f:
    experiments = f.read().split()
groups = {}
for name in experiments:
    m = analyze.NAME.match(name)
    d = os.path.join(data_dir, name)
    actual = analyze.read01(os.path.join(d, "obs_flips_actual.01"))
    row = {"shots": actual.size}
    for k, v in FILES.items():
        p = analyze.read01(os.path.join(d, f"obs_flips_predicted_by_{v}.01"))
        if p.size != actual.size:
            raise ValueError("shot count mismatch: " + name)
        row[k] = int((p != actual).sum())
    groups.setdefault((int(m.group(3)), int(m.group(4))), []).append(row)
print(f"experiments {len(experiments)}")
for dist in (3, 5):
    rounds = sorted(r for d, r in groups if d == dist and r > 1)
    for k in FILES:
        errs = [sum(x[k] for x in groups[(dist, r)]) for r in rounds]
        ns = [sum(x["shots"] for x in groups[(dist, r)]) for r in rounds]
        eps, sig = analyze.fit(rounds, errs, ns)
        line = f"d={dist} {k:4s} e = {eps:.4f} +/- {sig:.4f} ({len(rounds)} points)"
        if (k, dist) in analyze.PAPER:
            pe, ps = analyze.PAPER[(k, dist)]
            line += f"  paper {pe:.3f} +/- {ps:.3f}: {'within' if abs(eps - pe) <= ps else 'OUTSIDE'}"
        print(line)

"""Apply the comparisons of rule.md to the per-experiment rows."""
import math
import re

import numpy as np

DECODERS = [("mine", "err_mine"), ("pym", "err_pym"), ("corr", "err_corr"),
            ("bm", "err_bm"), ("tn", "err_tn")]
PAPER = {("tn", 3): (3.028, 0.023), ("tn", 5): (2.914, 0.016),
         ("bm", 3): (3.118, 0.025), ("bm", 5): (3.056, 0.015)}
NAME = re.compile(r"(surface_code|repetition_code)_b([XZ])_d(\d+)_r(\d+)_center_(\d+_\d+)\Z")


def read01(path):
    """One '0'/'1' per line -> uint8 array. Anything else is an error."""
    with open(path, "rb") as f:
        raw = np.frombuffer(f.read(), dtype=np.uint8)
    if raw.size % 2 or np.any(raw[1::2] != 10):
        raise ValueError("bad 01 file: " + path)
    bits = raw[0::2] - ord("0")
    if np.any(bits > 1):
        raise ValueError("bad 01 file: " + path)
    return bits


def fit(rounds, errors, shots):
    """Paper section XIII: weighted LSQ of log10(1-2P) against r, r=1 dropped."""
    r = np.array(rounds, dtype=float)
    p = np.array(errors, dtype=float) / np.array(shots, dtype=float)
    f = 1 - 2 * p
    var = (2 / (f * math.log(10))) ** 2 * p * (1 - p) / np.array(shots, dtype=float)
    x = np.stack([np.ones_like(r), r], axis=1)
    w = 1 / var
    cov = np.linalg.inv(x.T @ (w[:, None] * x))
    a, b = cov @ (x.T @ (w * np.log10(f)))
    eps = (1 - 10 ** b) / 2
    sig = 10 ** b * math.log(10) / 2 * math.sqrt(cov[1, 1])
    return 100 * eps, 100 * sig


def report(rows):
    out = []
    say = out.append

    shots = sum(int(r["shots"]) for r in rows)
    diff = sum(int(r["diff_vs_published"]) for r in rows)
    exact = sum(int(r["diff_vs_published"]) == 0 for r in rows)
    say(f"experiments {len(rows)}  shots {shots}  detection events {sum(int(r['fired']) for r in rows)}")
    say("")
    say("[1] shot by shot against published PyMatching predictions")
    say(f"differing shots {diff} of {shots} ({100 * diff / shots:.5f} %); "
        f"experiments with 0 differences: {exact} of {len(rows)}")
    say(f"verdict: {'REPRODUCED' if diff == 0 else 'NOT reproduced shot for shot'}")
    say("")
    say("[2] logical error count per experiment, mine vs published PyMatching")
    same = [r for r in rows if r["err_mine"] == r["err_pym"]]
    say(f"equal in {len(same)} of {len(rows)} experiments")
    tot_m = sum(int(r["err_mine"]) for r in rows)
    tot_p = sum(int(r["err_pym"]) for r in rows)
    say(f"total errors: mine {tot_m}  published {tot_p}  mine-published {tot_m - tot_p}")
    worst = 0.0
    for r in rows:
        n, m, p = int(r["shots"]), int(r["err_mine"]), int(r["err_pym"])
        se = math.sqrt(n * (p / n) * (1 - p / n)) or 1.0
        worst = max(worst, abs(m - p) / se)
    say(f"largest |difference| {worst:.3f} binomial standard errors")
    say("")

    say("[3] logical error per cycle, percent (fit over rounds >= 3 present)")
    surf = {}
    for r in rows:
        m = NAME.match(r["experiment"])
        if m and m.group(1) == "surface_code":
            surf.setdefault((int(m.group(3)), int(m.group(4))), []).append(r)
    results = {}
    for d in sorted({k[0] for k in surf}):
        rounds = sorted(k[1] for k in surf if k[0] == d and k[1] > 1)
        if len(rounds) < 2:
            continue
        for dec, col in DECODERS:
            if any(r[col] == "-" for rr in rounds for r in surf[(d, rr)]):
                continue
            errs = [sum(int(r[col]) for r in surf[(d, rr)]) for rr in rounds]
            ns = [sum(int(r["shots"]) for r in surf[(d, rr)]) for rr in rounds]
            eps, sig = fit(rounds, errs, ns)
            results[(dec, d)] = (eps, sig)
            line = f"d={d} {dec:4s} e = {eps:.4f} +/- {sig:.4f}  (rounds {rounds[0]}..{rounds[-1]}, {len(rounds)} points)"
            if (dec, d) in PAPER and len(rounds) == 12:
                pe, ps = PAPER[(dec, d)]
                line += f"  paper {pe:.3f} +/- {ps:.3f}: {'match' if abs(eps - pe) <= ps else 'NO MATCH'}"
            say(line)
    for d in sorted({k[1] for k in results}):
        if ("mine", d) in results and ("pym", d) in results:
            delta = results[("mine", d)][0] - results[("pym", d)][0]
            say(f"d={d} mine - published PyMatching = {delta:+.5f} points: "
                f"{'match' if abs(delta) < 0.001 else 'NO MATCH'}")
    say("")
    say("experiments with differing shots (name, differing, err_mine, err_published, first shots)")
    for r in rows:
        if r["diff_vs_published"] != "0":
            say(f"  {r['experiment']} {r['diff_vs_published']} {r['err_mine']} {r['err_pym']} {r['first_diff_shots']}")
    return "\n".join(out) + "\n"

"""Logical error per cycle and Lambda from Google's published Willow 105Q memory data (Zenodo 13273331),
fitted with ReCirq's own recirq.qec_memory.analysis functions, per patch and basis, then averaged, as in
Nature 638, 920 (2025). Published for ensembled matching synthesis: eps7 = (1.71 +- 0.03)e-3, Lambda = 2.04 +- 0.02.
"""
import hashlib
import numpy as np
from recirq.qec_memory.analysis import fit_logical_error_per_cycle, LambdaExperimentResults, SurfaceCodeParams

ROOT = "/home/quantumsw/willow/google_105Q_surface_code_d3_d5_d7"
CYCLES = np.array(list(range(10, 251, 20)))
PATCHES = {3: ["q10_7", "q2_7", "q4_5", "q4_9", "q6_11", "q6_3", "q6_7", "q8_5", "q8_9"],
           5: ["q4_7", "q6_5", "q6_9", "q8_7"], 7: ["q6_7"]}
SHOTS = 50000

def bits(path):
    a = np.fromfile(path, dtype=np.uint8)
    assert a.size == SHOTS and a.max() <= 1, path
    return a

for decoder in ["libra_decoder_with_rl_optimized_prior", "correlated_matching_decoder_with_rl_optimized_prior"]:
    print("== decoder", decoder)
    eps, err, avg_data = {}, {}, {}
    for d, patches in PATCHES.items():
        fits, leps = [], []
        for patch in patches:
            for basis in "XZ":
                lep = []
                for r in CYCLES:
                    base = f"{ROOT}/d{d}_at_{patch}/{basis}/r{r:02d}"
                    lep.append(np.mean(bits(f"{base}/obs_flips_actual.b8") ^ bits(f"{base}/decoding_results/{decoder}/obs_flips_predicted.b8")))
                lep = np.array(lep)
                popt, cov = fit_logical_error_per_cycle(CYCLES, lep, np.sqrt(lep * (1 - lep) / SHOTS))
                fits.append((popt[1], np.sqrt(cov[1, 1])))
                leps.append(lep)
        fits = np.array(fits)
        eps[d] = fits[:, 0].mean()
        err[d] = np.sqrt(np.sum(fits[:, 1] ** 2)) / len(fits)
        avg_data[d] = np.array(leps)
        print(f"d={d}: fits={len(fits)} eps={eps[d]:.6e} +- {err[d]:.1e}   full={eps[d]!r}")
    ds = np.array([3, 5, 7])
    y = np.log([eps[d] for d in ds])
    w = np.array([eps[d] / err[d] for d in ds])
    coef, cov = np.polyfit(ds, y, 1, w=w, cov="unscaled")
    lam = np.exp(-2 * coef[0])
    print(f"Lambda (weighted line through ln eps vs d) = {lam:.4f} +- {2 * lam * np.sqrt(cov[0, 0]):.4f}   full={float(lam)!r}")

    # ReCirq's own container: average over patches and bases first, then fit.
    res = LambdaExperimentResults(CYCLES, SHOTS, 1)
    for d, table in avg_data.items():
        for i, lep in enumerate(table):
            res.add_result(SurfaceCodeParams(d, "HV"[i % 2], (i // 2, 0)), lep.copy(), CYCLES.copy())
    res.fit_exponential()
    for d in (3, 5, 7):
        print(f"ReCirq LambdaExperimentResults d={d}: eps={res.fitted_ler[d]:.6e} +- {res.d_fitted_ler[d]:.1e}")

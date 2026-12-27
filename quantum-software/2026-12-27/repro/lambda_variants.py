# Sensitivity of Lambda (libra decoder) to choices the paper's main text does not fix.
import sys, numpy as np, scipy.optimize
sys.argv = ["x"]
src = open("/home/quantumsw/wrap/willow_lambda.py").read().split('for decoder in')[0]
exec(src)
D = "libra_decoder_with_rl_optimized_prior"
data = {}
for d, patches in PATCHES.items():
    data[d] = []
    for patch in patches:
        for basis in "XZ":
            lep = [np.mean(bits(f"{ROOT}/d{d}_at_{patch}/{basis}/r{r:02d}/obs_flips_actual.b8") ^
                           bits(f"{ROOT}/d{d}_at_{patch}/{basis}/r{r:02d}/decoding_results/{D}/obs_flips_predicted.b8")) for r in CYCLES]
            data[d].append(np.array(lep))
for name, first, weighted in [("cycles 10-250", 0, True), ("cycles 30-250", 1, True), ("cycles 50-250", 2, True), ("unweighted log-fidelity 10-250", 0, False)]:
    eps = {}
    for d in (3, 5, 7):
        vals = []
        for lep in data[d]:
            c, l = CYCLES[first:], lep[first:]
            if weighted:
                popt, _ = fit_logical_error_per_cycle(c, l, np.sqrt(l * (1 - l) / SHOTS))
                vals.append(popt[1])
            else:
                slope = np.polyfit(c, np.log(1 - 2 * l), 1)[0]
                vals.append((1 - np.exp(slope)) / 2)
        eps[d] = np.mean(vals)
    y = np.log([eps[3], eps[5], eps[7]])
    lam = np.exp(-2 * np.polyfit([3, 5, 7], y, 1)[0])
    print(f"{name}: eps3={eps[3]:.4e} eps5={eps[5]:.4e} eps7={eps[7]:.4e} Lambda(unweighted line)={lam:.4f}")

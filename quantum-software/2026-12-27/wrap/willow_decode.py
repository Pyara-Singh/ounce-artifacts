"""Decode published Willow detection events with ReCirq's recirq.qec_memory.decoding (stim + PyMatching).

Two priors: the published reinforcement-learned detector error model, and ReCirq's create_dem (SI1000, p=0.001,
built with stimflow from the published ideal circuit).
"""
import hashlib, sys
import numpy as np
import pymatching, stim
from recirq.qec_memory import decoding

ROOT = "/home/quantumsw/willow/google_105Q_surface_code_d3_d5_d7"
print("stim", stim.__version__, "pymatching", pymatching.__version__, flush=True)
for patch in sys.argv[1].split(","):
    for r in ("r10", "r50"):
        base = f"{ROOT}/{patch}/Z/{r}"
        circuit = stim.Circuit.from_file(f"{base}/circuit_ideal.stim")
        dets = stim.read_shot_data_file(path=f"{base}/detection_events.b8", format="b8",
                                        num_detectors=circuit.num_detectors)
        actual = np.fromfile(f"{base}/obs_flips_actual.b8", dtype=np.uint8).astype(bool)
        priors = {
            "published-rl-dem": stim.DetectorErrorModel.from_file(
                f"{base}/decoding_results/correlated_matching_decoder_with_rl_optimized_prior/error_model.dem"),
            "recirq-si1000-dem": decoding.create_dem(circuit, 0.001),
        }
        for name, dem in priors.items():
            pred = decoding.decode(dets, dem)[:, 0].astype(bool)
            text = str(dem).encode()
            print(f"{patch} Z {r} {name}: detectors={circuit.num_detectors} shots={len(dets)} "
                  f"logical_errors={int((pred ^ actual).sum())} "
                  f"pred_sha256={hashlib.sha256(np.packbits(pred).tobytes()).hexdigest()[:16]} "
                  f"dem_sha256={hashlib.sha256(text).hexdigest()[:16]}", flush=True)

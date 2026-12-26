"""Guest program, EXTRA (not part of rule.md): redo the recorded detection events
and observable flips from the raw measurements with Stim.

usage: m2d_check.py DATA_DIR EXPERIMENT_LIST
"""
import os
import sys

import numpy as np
import stim

import analyze

data_dir, list_path = sys.argv[1:3]
with open(list_path) as f:
    experiments = f.read().split()
tot = [0, 0, 0]
for name in experiments:
    d = os.path.join(data_dir, name)
    c = stim.Circuit.from_file(os.path.join(d, "circuit_ideal.stim"))
    read = lambda fn, n: stim.read_shot_data_file(
        path=os.path.join(d, fn), format="b8", num_measurements=n, bit_packed=True)
    meas = read("measurements.b8", c.num_measurements)
    sweep = read("sweep.b8", c.num_sweep_bits)
    dets = stim.read_shot_data_file(path=os.path.join(d, "detection_events.b8"), format="b8",
                                    num_detectors=c.num_detectors, bit_packed=True)
    actual = analyze.read01(os.path.join(d, "obs_flips_actual.01"))
    d2, o2 = c.compile_m2d_converter().convert(
        measurements=meas, sweep_bits=sweep, separate_observables=True, bit_packed=True)
    if d2.shape != dets.shape or o2.shape[0] != actual.size:
        raise ValueError("shape mismatch: " + name)
    dd = int(np.any(d2 != dets, axis=1).sum())
    od = int(((o2[:, 0] & 1) != actual).sum())
    tot[0] += actual.size
    tot[1] += dd
    tot[2] += od
    print(name, actual.size, dd, od, flush=True)
print(f"TOTAL shots {tot[0]} shots_with_differing_detection_events {tot[1]} differing_observable_flips {tot[2]}")

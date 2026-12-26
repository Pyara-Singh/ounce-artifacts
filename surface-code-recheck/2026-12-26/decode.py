"""Guest program: decode the recorded detection events and compare (see rule.md).

usage: decode.py DATA_DIR EXPERIMENT_LIST

Everything that is compared between emulators goes to stdout (the guest's view
of --root is read-only under the emulator): one ROW line and one PRED line
(base64 of the bit-packed predictions, little-endian) per experiment, then the
report. Timing goes to stderr.
"""
import base64
import os
import sys
import time

import numpy as np
import pymatching
import stim

import analyze

PUBLISHED = {
    "pym": "obs_flips_predicted_by_pymatching.01",
    "corr": "obs_flips_predicted_by_correlated_matching.01",
    "bm": "obs_flips_predicted_by_belief_matching.01",
    "tn": "obs_flips_predicted_by_tensor_network_contraction.01",
}


def main():
    data_dir, list_path = sys.argv[1:3]
    with open(list_path) as f:
        experiments = f.read().split()
    print(f"# numpy {np.__version__} stim {stim.__version__} pymatching {pymatching.__version__}")
    cols = ["experiment", "shots", "detectors", "fired", "diff_vs_published",
            "err_mine", "err_pym", "err_corr", "err_bm", "err_tn", "first_diff_shots"]
    print("\t".join(["COLS"] + cols))
    rows = []
    for name in experiments:
        t0 = time.monotonic()
        d = os.path.join(data_dir, name)
        circuit = stim.Circuit.from_file(os.path.join(d, "circuit_ideal.stim"))
        dem = stim.DetectorErrorModel.from_file(os.path.join(d, "circuit_detector_error_model.dem"))
        if (circuit.num_detectors, circuit.num_observables) != (dem.num_detectors, 1) or dem.num_observables != 1:
            raise ValueError("circuit and DEM disagree: " + name)
        dets = stim.read_shot_data_file(
            path=os.path.join(d, "detection_events.b8"), format="b8",
            num_detectors=dem.num_detectors, bit_packed=True)
        actual = analyze.read01(os.path.join(d, "obs_flips_actual.01"))
        shots = dets.shape[0]
        published = {k: analyze.read01(os.path.join(d, v))
                     for k, v in PUBLISHED.items() if os.path.exists(os.path.join(d, v))}
        if actual.size != shots or any(v.size != shots for v in published.values()):
            raise ValueError("shot count mismatch: " + name)

        matching = pymatching.Matching.from_detector_error_model(dem)
        t1 = time.monotonic()
        pred = matching.decode_batch(dets, bit_packed_shots=True)[:, 0].astype(np.uint8)
        t2 = time.monotonic()

        diff = np.flatnonzero(pred != published["pym"])
        fired = int(np.unpackbits(dets, axis=1, bitorder="little").sum(dtype=np.int64))
        err = lambda p: int((p != actual).sum())
        row = [name, shots, dem.num_detectors, fired, diff.size, err(pred)]
        row += [err(published[k]) if k in published else "-" for k in PUBLISHED]
        row += [",".join(map(str, diff[:5])) or "-"]
        row = [str(v) for v in row]
        rows.append(dict(zip(cols, row)))
        print("\t".join(["ROW"] + row))
        print("PRED", name, base64.b64encode(np.packbits(pred, bitorder="little").tobytes()).decode(), sep="\t")
        sys.stdout.flush()
        print(f"{name}: load {t1-t0:.1f}s decode {t2-t1:.1f}s diff {diff.size}", file=sys.stderr, flush=True)
    print("REPORT")
    print(analyze.report(rows), end="")


if __name__ == "__main__":
    main()

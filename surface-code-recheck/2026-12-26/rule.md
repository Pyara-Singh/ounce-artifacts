# Rule (fixed before anything was decoded; not to be edited afterwards)

At the time of writing I had read: the archive README, the zip file listing
(names and sizes), and the paper text. I had not opened any detection_events,
obs_flips_* or .dem file, and had decoded nothing (real or synthetic).

## Data
Zenodo 6804040, google_qec3v5_experiment_data.zip, md5 a7fd8b481c3087090093106382dc217d.

## Software (pinned)
numpy 1.26.4, scipy 1.17.1, networkx 3.7, matplotlib 3.11.2 (imported by
PyMatching, not otherwise used), stim 1.16.0 and PyMatching 2.4.0.
PyPI has no aarch64 Linux wheels for stim or PyMatching, so both are
cross-compiled from their sdists with clang 18.1.3, -O3 -DNDEBUG
-ffp-contract=off (PyMatching against the stim commit it pins, 1320ad7).
-ffp-contract=off is chosen now so that aarch64 does not fuse multiply-adds
that an x86-64 baseline build would not.

## Decoder
pymatching.Matching.from_detector_error_model(stim.DetectorErrorModel of the
experiment's circuit_detector_error_model.dem), decode_batch over
detection_events.b8, all default options. All shots of each selected experiment.
(The README says the published PyMatching predictions used this DEM for all
shots. It does not say which PyMatching version.)

## Which experiments
Timing is measured in the emulator on SYNTHETIC shots sampled from
circuit_noisy.stim (never on the recorded detection events), for
surface d=3 r=13, surface d=5 r=13 and the repetition code. Predicted emulator
CPU time is scaled linearly in shots x rounds. Take the first tier predicted
at <= 75 minutes of CPU:

- Tier 1: all 130 surface-code experiments (d=3 x 4 patches and d=5, bases X
  and Z, r = 1,3,...,25) plus the repetition-code experiment.
- Tier 2: the 130 surface-code experiments, without the repetition code.
- Tier 3: surface code with r in {1,5,9,13,17,21,25} (all patches, both bases).
- Tier 4: surface code with r in {5,13,25} (all patches, both bases).

## What counts as a match
1. Shot by shot: my flip == the line of obs_flips_predicted_by_pymatching.01.
   An experiment matches only with 0 differing shots; the run "reproduces the
   published predictions" only if the total is 0. No tolerance.
2. Logical error count per experiment (prediction != obs_flips_actual.01),
   mine vs the published PyMatching file: match = equal integers. Differences
   are also given in binomial standard errors, as information only.
3. Logical error per cycle (paper section XIII): for each distance and round,
   P(r) = errors / shots pooled over both bases and all patches; F = 1 - 2P;
   drop r = 1; weighted least squares of log10 F against r with weights from
   the binomial variance of P; e = (1 - 10^slope) / 2. Uncertainty from the
   fit's parameter covariance.
   - mine vs published PyMatching predictions: match = equal to 0.001
     percentage points.
   - check of my fitting code: the published tensor-network and
     belief-matching predictions, fitted the same way, against the paper's
     e3 = 3.028 +/- 0.023 %, e5 = 2.914 +/- 0.016 % (tensor network) and
     e3 = 3.118 +/- 0.025 %, e5 = 3.056 +/- 0.015 % (belief matching):
     match = within the paper's quoted +/-. (Only if a tier with all rounds
     is run; these need no decoding.)
4. Emulator vs qemu-aarch64: every output file of the guest program
   (predictions and summary) byte-identical. Any difference, crash or
   different exit status is a failure.

## Allowed follow-up if something differs (does not change the verdicts)
- A native x86-64 run of the same versions (official wheels).
- For differing shots, compute the minimum matching weight separately for
  "observable flipped" and "not flipped", to say whether it is an equal-weight
  tie or one side is not minimum weight.
No other decoder versions or options will be tried to make numbers agree.

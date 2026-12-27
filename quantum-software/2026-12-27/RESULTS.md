# Published quantum programs under ounce-core 1.3.0 vs QEMU 8.2.2 (AArch64 Linux)

<!-- copied from the run's report; only machine paths were rewritten -->
**After the run:** the one ounce-core gap found here (`setfsuid`/`setfsgid`) was fixed in ounce-core pull request 1716.
No quantum hardware was used: every program here simulates a quantum computer on an ordinary processor.
The engine under test was built from ounce-core commit `65369cb7709803513a0faf1ade4acb6662561844`.

Files: `results.tsv` (one row per run), `outputs.tar.gz` (command, stdout and stderr of every run), `tools/` and `wrap/`
(what was run), `repro/`, and the `*.sha256` lists of downloaded data and built modules.

`results.tsv` has every run, probes and reproducers included. Five have differing stdout: two test logs (paths and
durations), one example that prints wall-clock timings, the `setfsuid` reproducer (the gap above) and `rng1`, a probe
of unseeded randomness.

`$Q` is the working folder of the run and `$R` the guest root (Ubuntu 24.04 arm64).

## Result

* No difference in computed results between ounce-core and the QEMU reference, once the reference CPU has SME/SVE off.
* One ounce-core gap found: syscalls 151/152 (`setfsuid`/`setfsgid`) return `-ENOSYS`. It adds two diagnostic lines to stderr in the pytest runs; no result changed.
* One reference-side fault: under QEMU's default CPU (SME on) NumPy/OpenBLAS returns wrong complex matrix products. ounce-core is correct.
* QDK: 77 of 77 Q# programs have identical stdout and stderr (76 exit 0, 1 exit 1 on both). No QDK failure specific to ounce-core.
* ReCirq/Willow: ε7 reproduced within the published uncertainty; Λ is 2.064 against a published 2.04 ± 0.02.
* ounce-core took about 6 to 20 times as long as QEMU on the longer runs.

One run per program per engine, on a shared 4-CPU machine; agreement is evidence for these inputs only.

## Setup

* Engine under test: `$E/ounce-main` (SHA-256 `daea16f7fc1f46f037d7149135a3a8df7fcff1ca095ef9c535228d704510a7d5`), `run-elf --root=R --inherit-env`.
* Reference: `qemu-aarch64` 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20), `-L R -cpu max,pauth-impdef=on,sve=off`. `pauth-impdef=on` only speeds QEMU up.
  The first Cirq batch ran with SME on (without `sve=off`) and those outputs matched anyway, except `phase_estimator.py` (finding 2).
* Guest: Ubuntu 24.04 arm64, Python 3.12.3. Same `env -i` for both: `PYTHONPATH`, `OPENBLAS_NUM_THREADS=1`, `PYTHONHASHSEED=0`,
  `PYTHONDONTWRITEBYTECODE=1`, `MPLBACKEND=Agg`, `MPLCONFIGDIR`, `HOME=/tmp`, `LC_ALL=C.UTF-8` (`Q/tools/both.sh`).
* Compared: exit status, stdout bytes, stderr bytes (minus the `[run-elf] engine=` line). Instruction counts are from `--report-json`.
* Project code is unchanged. Wrappers in `R/home/quantumsw/wrap`:
  * `seeded.py`: seeds `random` (also `random.seed(None)`), `numpy.random`, `numpy.random.default_rng(None)` and
    `cirq.value.reseed_default_prng` with 1234 (`QSEED`), copies Matplotlib's font cache to `/tmp`; `QFIGS=1` prints figure pixel hashes.
    The `default_rng` patch was added partway through OpenFermion; earlier runs matched without it.
  * `nbrun.py` runs notebook code cells in order; `qdk_run.py` sets the Q# quantum and classical seeds to 1234 and turns telemetry off.

## Findings

### 1. ounce-core: `setfsuid`/`setfsgid` are unimplemented

Linux never fails these calls; they return the previous id. ounce-core returns `-ENOSYS`.

    # R/home/quantumsw/repro/setfsuid.py
    import ctypes
    libc = ctypes.CDLL(None, use_errno=True)
    for name in ("setfsuid", "setfsgid"):
        r = getattr(libc, name)(-1)
        print(name, r, ctypes.get_errno())

| | stdout | stderr |
|---|---|---|
| QEMU (guest uid 0) | `setfsuid 0 0` / `setfsgid 0 0` | empty |
| ounce-core | `setfsuid -1 38` / `setfsgid -1 38` | `unimplemented Linux syscall 151` / `152` |

* Real trigger: `python3 -c "import readline"` with `TERM=dumb` (`repro/readline_import.py`). `qemu -strace` shows `setfsuid`/`setfsgid`
  around the terminfo open (ncurses). pytest imports `readline`, so both pytest runs show the two lines. Nothing else in the output changes.
* Root cause: `src/linux/syscalls.rs` has no arm for 151 or 152; the sibling arms (144, 146, 147, 149) are near lines 3390-3414
  (worktree `~/swarm/decode` at `eab502fd`; the tested binary may be from another commit).
* Possible fix (not applied): `151 => UID as i64, 152 => GID as i64`. The guest has one uid and gid, so that is the previous id in every case.

### 2. Reference: wrong complex matmul under QEMU when SME is on

    cd R/home/quantumsw/work
    env -i PYTHONPATH=/home/quantumsw/site OPENBLAS_NUM_THREADS=1 OPENBLAS_VERBOSE=2 PYTHONDONTWRITEBYTECODE=1 \
      qemu-aarch64 [-cpu X] -L R R/usr/bin/python3.12 /home/quantumsw/repro/zdot.py

| CPU / engine | OpenBLAS core | first row of `a @ a.T.conj()` |
|---|---|---|
| QEMU default, `max,pauth-impdef=on` | armv9sme | `[(14+0j), (38+0j), 0j]` (wrong) |
| QEMU `sme=off` | armv8sve | correct |
| QEMU `sve=off` | armv8 | `[(70+0j), (190+0j), (310+0j)]` (correct) |
| QEMU default + `OPENBLAS_CORETYPE=ARMV8` | armv8 | correct |
| ounce-core | armv8 | identical to `sve=off` |

Effect: Cirq's `phase_estimator.py` exited 1 ("Not a unitary matrix") under the default QEMU CPU and 0 under ounce-core.
I did not separate whether QEMU's SME emulation or OpenBLAS's SME kernel is at fault.

### 3. Differences that are not emulator faults

* Unseeded randomness. Cirq has its own OS-seeded generator; `quantum_teleportation.py` calls `random.seed(None)`; SciPy's ARPACK takes its
  start vector from `default_rng(None)`, so `intro_to_openfermion` energies differ in the last few digits between two QEMU runs. Seeded: identical.
* `two_qubit_gate_compilation.py`: the only two differing lines are wall-clock timings it prints.
* pytest logs: paths print differently because `qemu -L` is a prefix redirect (host `sys.executable`, host cwd), not a chroot.
  After normalising paths and durations: Cirq tests identical; pennylane-cirq tests differ in no other line.
* `qec-smoke` stderr: `--root` is read-only under ounce-core, so Matplotlib warns that `MPLCONFIGDIR` is not writable.
* `basic_arithmetic.py` exits 1 on both: its `main()` needs a 16 GiB matrix. Cirq's own test uses `n=2` and passes on both.
* pennylane-cirq `test_sample.py::TestTensorSample::test_projector` fails or passes with the seed (QEMU: seed 1 two fail, seed 2 both pass,
  seed 7 and 1234 one fails). Same result on both engines at seed 1234.
* My first Stim/PyMatching cross-build linked two static copies of libstdc++. It failed on both engines (segfault or parse error, differently
  per run; under ounce-core once a `memory_fault`). Relinked against the guest's `libstdc++.so.6`, all runs match. Logs: `runs/recirq-badbuild`.

## 1. Cirq v1.8.0: `examples/`

All 26 runnable example scripts (`stabilizer_code.py` is a library module, covered by its test), extra `shor.py` and figure-hash runs, then
the project's `examples/` tests: **92 passed on both** (`-o addopts=` because its addopts need pytest-benchmark and xdist).

| run | rc qemu / ounce | stdout (bytes) | stderr | insns (ounce) | s qemu / ounce |
|---|---|---|---|---|---|
| cirq-basic_arithmetic | 1 / 1 | same (288989) | same | 13286189181 | 48 / 362 |
| cirq-bb84 | 0 / 0 | same (1402) | same | 6390349365 | 24 / 168 |
| cirq-bcs_mean_field | 0 / 0 | same (21087) | same | 6856058637 | 30 / 201 |
| cirq-bell_inequality | 0 / 0 | same (968) | same | 6344020905 | 25 / 186 |
| cirq-bernstein_vazirani | 0 / 0 | same (1432) | same | 6357062769 | 34 / 237 |
| cirq-deutsch | 0 / 0 | same (260) | same | 6333071775 | 29 / 228 |
| cirq-direct_fidelity_estimation | 0 / 0 | same (415) | same | 6398591339 | 28 / 197 |
| cirq-examples-tests | 0 / 0 | DIFF (16982) | DIFF | 60442141191 | 146 / 1505 |
| cirq-grover | 0 / 0 | same (716) | same | 6349101720 | 22 / 228 |
| cirq-heatmaps | 0 / 0 | same (0) | same | 8444286968 | 27 / 262 |
| cirq-heatmaps-figs | 0 / 0 | same (557) | same | 9477434250 | 37 / 278 |
| cirq-hello_qubit | 0 / 0 | same (88) | same | 6328372879 | 169 / 241 |
| cirq-hhl | 0 / 0 | same (765) | same | 12943926968 | 48 / 416 |
| cirq-hidden_shift_algorithm | 0 / 0 | same (1138) | same | 6360416080 | 21 / 212 |
| cirq-magic_square | 0 / 0 | same (8600) | same | 9183058297 | 31 / 278 |
| cirq-noisy_simulation_example | 0 / 0 | same (846) | same | 8058454270 | 33 / 254 |
| cirq-phase_estimator | 0 / 0 | same (1225) | same | 8262204228 | 31 / 230 |
| cirq-qaoa | 0 / 0 | same (4350) | same | 9534900845 | 31 / 314 |
| cirq-quantum_fourier_transform | 0 / 0 | same (1243) | same | 6346690233 | 26 / 213 |
| cirq-quantum_teleportation | 0 / 0 | same (1117) | same | 6355412423 | 26 / 200 |
| cirq-quantum_volume | 0 / 0 | same (335) | same | 15350207059 | 38 / 399 |
| cirq-qubit_characterizations-figs | 0 / 0 | same (4370) | same | 18890213785 | 56 / 527 |
| cirq-qubit_characterizations_example | 0 / 0 | same (0) | same | 17514727979 | 47 / 459 |
| cirq-shor-naive | 0 / 0 | same (32) | same | 6331480492 | 23 / 153 |
| cirq-shor-quantum | 0 / 0 | same (32) | same | 20054600118 | 39 / 438 |
| cirq-shors_code | 0 / 0 | same (472) | same | 6637691577 | 23 / 218 |
| cirq-simon_algorithm | 0 / 0 | same (1264) | same | 10329451567 | 49 / 347 |
| cirq-superdense_coding | 0 / 0 | same (1048) | same | 6401072829 | 25 / 197 |
| cirq-swap_networks | 0 / 0 | same (7472) | same | 6459485085 | 27 / 185 |
| cirq-two_qubit_gate_compilation | 0 / 0 | DIFF (327) | same | 59522198247 | 137 / 1611 |

## 2. OpenFermion v1.8.1: tutorials

Seven of the eight notebooks in `docs/tutorials`. Not run: `intro_workshop_exercises` (needs PySCF); the one `geometry_from_pubchem` cell of
`intro_to_openfermion` (needs network). No H2 ground-energy computation was added.

| run | rc qemu / ounce | stdout (bytes) | stderr | insns (ounce) | s qemu / ounce |
|---|---|---|---|---|---|
| of-binary_code_transforms | 0 / 0 | same (4402) | same | 6932858459 | 21 / 163 |
| of-bosonic_operators | 0 / 0 | same (2398) | same | 6508511366 | 20 / 152 |
| of-circuits_1_basis_change | 0 / 0 | same (2847) | same | 6666169970 | 19 / 154 |
| of-circuits_2_diagonal_coulomb_trotter | 0 / 0 | same (118404) | same | 10199310536 | 25 / 244 |
| of-circuits_3_arbitrary_basis_trotter | 0 / 0 | same (35710) | same | 7283269807 | 30 / 200 |
| of-intro_to_openfermion | 0 / 0 | same (17300) | same | 7466957684 | 24 / 180 |
| of-jordan_wigner_and_bravyi_kitaev_transforms | 0 / 0 | same (4379) | same | 6758452375 | 25 / 167 |

## 3. pennylane-cirq v0.44.0

Documented usage from `doc/devices` (simulator, gradient, custom `GridQubit`, shots, mixed simulator, Pasqal device): identical.
Test suite: **616 passed, 1 failed, 2 collection errors on both** (the errors are the qsim tests: no aarch64 `qsimcirq` wheel).
The Pasqal device here is a local Cirq simulator. No Pasqal cloud service or API key was used.

| run | rc qemu / ounce | stdout (bytes) | stderr | insns (ounce) | s qemu / ounce |
|---|---|---|---|---|---|
| plcirq-tests | 1 / 1 | DIFF (135289) | DIFF | 33177606691 | 88 / 855 |
| plcirq-usage | 0 / 0 | same (234) | same | 10621021784 | 31 / 252 |

## 4. ReCirq (`ccbc0b1c`, `recirq/qec_memory`) on Google's Willow data

**Data:** Zenodo record 13273331, "Data for 'Quantum error correction below the surface code threshold'" (Google Quantum AI, CC-BY-4.0),
`google_105Q_surface_code_d3_d5_d7.zip` (5,716,907,033 bytes, listed md5 `21fa6ad35b395d838ebcdbc92e364a12`). I fetched 1122 members by
HTTP range requests (each CRC-32 checked by `zipfile`; the whole-file md5 is therefore not checked). Per-member SHA-256: `Q/willow.sha256`.
**Paper:** Nature 638, 920 (2025), <https://doi.org/10.1038/s41586-024-08449-y> (text read via PubMed Central, PMC11864966).

**Published number reproduced** (ensembled matching synthesis = `libra` decoder, RL prior; d = 3, 5, 7; 50,000 shots; cycles 10 to 250):

| | this run (identical on both) | published |
|---|---|---|
| ε7 per cycle | 1.720e-3 | (1.71 ± 0.03)e-3 |
| Λ | 2.064 | 2.04 ± 0.02 |

* Method (`wrap/willow_lambda.py`): ReCirq's `fit_logical_error_per_cycle` per patch and basis, average ε per distance, weighted line through ln ε.
* Λ is 0.024 above the published value, slightly more than its stated uncertainty. Fit choices move it from 2.03 to 2.11
  (`repro/lambda_variants.py`, QEMU only). ReCirq's `LambdaExperimentResults` (average, then fit) gives ε = 6.72e-3, 3.51e-3, 1.89e-3, so Λ ≈ 1.89.
* The script also prints the correlated-matching RL decoder: Λ = 1.918 (no published figure compared).

**Decoding** (`wrap/willow_decode.py`): ReCirq's `decoding.decode` (plain PyMatching) on published detection events, d3_at_q4_5, d5_at_q4_7,
d7_at_q6_7, basis Z, r10 and r50, with the published RL error model and ReCirq's SI1000 `create_dem`: 12 decodes of 50,000 shots.
Error counts and prediction hashes are identical. Plain matching has more errors than the published correlated matching
(d7 r50: 7509 vs 4061), so there is no published per-shot reference for these.

**Built from source** (PyPI has no aarch64 wheels): Stim 1.16.0 and PyMatching 2.4.0, cross-compiled with host `aarch64-linux-gnu-gcc-13`
(`Q/tools/build_qec.sh`, not the projects' own build systems; hashes of the modules in `Q/qecsite.sha256`).

| run | rc qemu / ounce | stdout (bytes) | stderr | insns (ounce) | s qemu / ounce |
|---|---|---|---|---|---|
| qec-smoke | 0 / 0 | same (21) | DIFF | 8097655139 | 27 / 240 |
| recirq-willow-decode-d3d5 | 0 / 0 | same (1140) | same | 58868783764 | 87 / 1357 |
| recirq-willow-decode-d7 | 0 / 0 | same (585) | same | 94030198885 | 100 / 1948 |
| recirq-willow-lambda | 0 / 0 | same (1157) | same | 11838221214 | 34 / 346 |

## 5. Microsoft QDK v1.35.0 (commit `45be30b8`)

`qdk` 1.35.0 aarch64 wheel (`33d389b6233b343ac9e7e08901b5be379064d3d73061163a7a926fde3fa3ea68`), `pyqir` 0.12.9
(`d1ba12a1dd1c1ea113df2d0c5423bf9d4f3ccdde36bb20b872da16a2bad223ce`). Telemetry off (`QDK_PYTHON_TELEMETRY=none`).
Every `.qs` file in `samples/getting_started`, `algorithms`, `algorithms/Ising` and `language` (75), plus the projects
`MajoranaQubits` and `MultiFileProject`: one evaluation, then 100 seeded shots.

* `language/CustomMeasurements` exits 1 on both with the same Q# error ("Qubit0 released while not in |0⟩ state"): the sample itself.
* `Shor.qs` needs 101 s (QEMU) and 2019 s (ounce-core); identical.
* `SimpleVQE.qs`: 100 shots did not finish in 900 s on either engine; rerun with `QSHOTS=2`: identical.
* Not run: `algorithms/HypercubeLookup` (fetches a GitHub dependency at run time) and the other `samples/` folders (OpenQASM, chemistry,
  estimation, qre, python_interop, notebooks, testing, circuit_integration, physical_qubit_addressing).

| run | rc qemu / ounce | stdout (bytes) | stderr | insns (ounce) | s qemu / ounce |
|---|---|---|---|---|---|
| qdk-algorithms-BernsteinVazirani | 0 / 0 | same (102) | same | 938557609 | 3 / 20 |
| qdk-algorithms-BernsteinVaziraniNISQ | 0 / 0 | same (126) | same | 802411949 | 3 / 20 |
| qdk-algorithms-BitFlipCode | 0 / 0 | same (337) | same | 796444298 | 3 / 20 |
| qdk-algorithms-DeutschJozsa | 0 / 0 | same (124) | same | 2997881925 | 5 / 69 |
| qdk-algorithms-DeutschJozsaNISQ | 0 / 0 | same (198) | same | 815228897 | 4 / 16 |
| qdk-algorithms-DotProductViaPhaseEstimation | 0 / 0 | same (717) | same | 2448448059 | 6 / 74 |
| qdk-algorithms-Grover | 0 / 0 | same (453) | same | 1118478372 | 4 / 30 |
| qdk-algorithms-HiddenShift | 0 / 0 | same (253) | same | 2240718648 | 5 / 52 |
| qdk-algorithms-HiddenShiftNISQ | 0 / 0 | same (140) | same | 840831048 | 3 / 21 |
| qdk-algorithms-Ising-Simple1dIsingOrder1 | 0 / 0 | same (3051) | same | 2611206363 | 7 / 40 |
| qdk-algorithms-Ising-Simple2dIsingOrder1 | 0 / 0 | same (3943) | same | 2397596799 | 3 / 39 |
| qdk-algorithms-Ising-Simple2dIsingOrder2 | 0 / 0 | same (3745) | same | 2461626954 | 3 / 38 |
| qdk-algorithms-MajoranaQubits | 0 / 0 | same (96) | same | 780066354 | 2 / 14 |
| qdk-algorithms-PhaseEstimation | 0 / 0 | same (316) | same | 2121433058 | 5 / 56 |
| qdk-algorithms-PhaseFlipCode | 0 / 0 | same (1045) | same | 816868216 | 3 / 24 |
| qdk-algorithms-QRNG | 0 / 0 | same (2269) | same | 942803037 | 4 / 29 |
| qdk-algorithms-Shor | 0 / 0 | same (502) | same | 116698466398 | 101 / 2019 |
| qdk-algorithms-SimplePhaseEstimation | 0 / 0 | same (468) | same | 1478409683 | 3 / 35 |
| qdk-algorithms-SimpleVQE | 0 / 0 | same (590) | same | 53758909591 | 51 / 1038 |
| qdk-algorithms-SuperdenseCoding | 0 / 0 | same (233) | same | 790825196 | 2 / 14 |
| qdk-algorithms-Teleportation | 0 / 0 | same (1256) | same | 839088395 | 2 / 15 |
| qdk-algorithms-ThreeQubitRepetitionCode | 0 / 0 | same (90) | same | 889287841 | 2 / 15 |
| qdk-getting_started-BellPair | 0 / 0 | same (228) | same | 771230159 | 3 / 21 |
| qdk-getting_started-BellStates | 0 / 0 | same (1670) | same | 811645609 | 4 / 17 |
| qdk-getting_started-CatStates | 0 / 0 | same (288) | same | 785441674 | 3 / 20 |
| qdk-getting_started-Entanglement | 0 / 0 | same (228) | same | 771497202 | 3 / 18 |
| qdk-getting_started-JointMeasurement | 0 / 0 | same (517) | same | 787335424 | 2 / 21 |
| qdk-getting_started-Measurement | 0 / 0 | same (110) | same | 773813661 | 3 / 17 |
| qdk-getting_started-QuantumHelloWorld | 0 / 0 | same (107) | same | 765307658 | 4 / 22 |
| qdk-getting_started-RandomBits | 0 / 0 | same (1041) | same | 777563465 | 2 / 18 |
| qdk-getting_started-SimpleTeleportation | 0 / 0 | same (221) | same | 777113347 | 2 / 16 |
| qdk-getting_started-Superposition | 0 / 0 | same (202) | same | 767175202 | 2 / 22 |
| qdk-language-ArithmeticOperators | 0 / 0 | same (80) | same | 766136617 | 2 / 13 |
| qdk-language-Array | 0 / 0 | same (593) | same | 778542968 | 2 / 13 |
| qdk-language-BigInt | 0 / 0 | same (371) | same | 770121556 | 2 / 13 |
| qdk-language-BitwiseOperators | 0 / 0 | same (594) | same | 776394664 | 2 / 13 |
| qdk-language-Bool | 0 / 0 | same (244) | same | 766736582 | 2 / 13 |
| qdk-language-BreakAndContinue | 0 / 0 | same (94) | same | 785885095 | 2 / 14 |
| qdk-language-ClassConstraints | 0 / 0 | same (164) | same | 778305791 | 2 / 14 |
| qdk-language-Comments | 0 / 0 | same (76) | same | 763773649 | 2 / 13 |
| qdk-language-ComparisonOperators | 0 / 0 | same (1150) | same | 777934632 | 2 / 14 |
| qdk-language-ConditionalBranching | 0 / 0 | same (181) | same | 767203425 | 2 / 13 |
| qdk-language-CopyAndUpdateOperator | 0 / 0 | same (218) | same | 767067982 | 2 / 14 |
| qdk-language-CustomMeasurements | 1 / 1 | same (12) | same | 760972966 | 2 / 13 |
| qdk-language-DataTypes | 0 / 0 | same (323) | same | 770591994 | 2 / 14 |
| qdk-language-Diagnostics | 0 / 0 | same (244) | same | 773718555 | 2 / 14 |
| qdk-language-Double | 0 / 0 | same (96) | same | 763855108 | 2 / 13 |
| qdk-language-EntryPoint | 0 / 0 | same (76) | same | 763792226 | 2 / 13 |
| qdk-language-FailStatement | 0 / 0 | same (80) | same | 766168766 | 2 / 14 |
| qdk-language-ForLoops | 0 / 0 | same (80) | same | 768471587 | 2 / 13 |
| qdk-language-Functions | 0 / 0 | same (80) | same | 764065400 | 2 / 14 |
| qdk-language-GettingStarted | 0 / 0 | same (80) | same | 763804775 | 2 / 14 |
| qdk-language-Int | 0 / 0 | same (309) | same | 769471059 | 2 / 13 |
| qdk-language-LambdaExpression | 0 / 0 | same (333) | same | 775766136 | 2 / 14 |
| qdk-language-LogicalOperators | 0 / 0 | same (80) | same | 764742784 | 2 / 13 |
| qdk-language-MultiFileProject | 0 / 0 | same (141) | same | 770991534 | 2 / 14 |
| qdk-language-Namespaces | 0 / 0 | same (132) | same | 765291622 | 2 / 13 |
| qdk-language-Operations | 0 / 0 | same (134) | same | 766571360 | 2 / 13 |
| qdk-language-Parallel | 0 / 0 | same (80) | same | 873569510 | 2 / 15 |
| qdk-language-PartialApplication | 0 / 0 | same (214) | same | 773173229 | 2 / 14 |
| qdk-language-Pauli | 0 / 0 | same (185) | same | 770196722 | 2 / 13 |
| qdk-language-QuantumMemory | 0 / 0 | same (80) | same | 776555863 | 2 / 14 |
| qdk-language-Qubit | 0 / 0 | same (323) | same | 777690068 | 2 / 14 |
| qdk-language-Range | 0 / 0 | same (1014) | same | 785212269 | 2 / 14 |
| qdk-language-RepeatUntilLoops | 0 / 0 | same (80) | same | 768325140 | 2 / 14 |
| qdk-language-Result | 0 / 0 | same (120) | same | 766682511 | 2 / 13 |
| qdk-language-ReturnStatement | 0 / 0 | same (80) | same | 764693267 | 2 / 13 |
| qdk-language-Specializations | 0 / 0 | same (80) | same | 800681405 | 2 / 14 |
| qdk-language-String | 0 / 0 | same (176) | same | 765274657 | 2 / 13 |
| qdk-language-Ternary | 0 / 0 | same (119) | same | 764949203 | 2 / 13 |
| qdk-language-TestAttribute | 0 / 0 | same (80) | same | 764158716 | 2 / 14 |
| qdk-language-Tuple | 0 / 0 | same (392) | same | 773403131 | 2 / 14 |
| qdk-language-TypeDeclarations | 0 / 0 | same (80) | same | 764593775 | 2 / 13 |
| qdk-language-Unit | 0 / 0 | same (80) | same | 764347891 | 2 / 14 |
| qdk-language-Variables | 0 / 0 | same (345) | same | 768933619 | 2 / 14 |
| qdk-language-WhileLoops | 0 / 0 | same (80) | same | 764482547 | 2 / 14 |
| qdk-language-WithinApply | 0 / 0 | same (80) | same | 765619570 | 2 / 14 |

## Downloads (all SHA-256 recorded)

GitHub tarballs from codeload (none refused), in `Q/dl/src-*`:

| project | ref | SHA-256 |
|---|---|---|
| Cirq | v1.8.0 (`88f33b71` tag object, commit `e3865f7b`) | `c5773817f23d94040bd4361058dbd847dceab05f5b09f30158576f45576d85d4` |
| OpenFermion | v1.8.1 `d48c12a6` | `77f4a2ec645f6f23377bdd12fc1f68a37783cf495cf831edf8cc5bf57961a340` |
| pennylane-cirq | v0.44.0 `b34b92da` | `e5eb30114763a78d6e55ee960aac803a86e8f902c5499c2cf99d0f32c19ddc10` |
| ReCirq | `ccbc0b1c` | `022252f613575edf864496f213482d4f85284c58c78d83a327f4b78a267e9436` |
| Stim (for PyMatching) | `1320ad7e` | `5c1cb841d465e3a60787ff91ea20e984276ed39ac9cdfebf64086a37311aebc0` |
| QDK | v1.35.0 `45be30b8` | `1bb929a9a3100de07499f65706d8a72e8a7884d8da81dccab5c6ff56a33f2c42` |

PyPI wheels (versions are in the file names): `Q/dl/wheels.sha256` (70), `Q/recirqdeps.sha256` (29), `Q/pygltf.sha256` (9);
pybind11 2.11.1 `33cdd02a6453380dd71cc70357ce388ad1ee8d32bd0e38fc22b273d050aa29b3`; QDK wheels above.
Sdists (stim, pymatching, stimcirq, stimflow, wget): `Q/dl/sdists.sha256`. Debs for the cross-build: `Q/dl/debs.sha256`. Willow: `Q/willow.sha256`.

## Rerun

    Q=$Q
    $Q/tools/cirq_batch.sh && $Q/tools/cirq_batch2.sh
    . $Q/tools/env.sh
    PP=$CX:/home/quantumsw/site $Q/tools/both.sh cirq-examples-tests /home/quantumsw/wrap/seeded.py /home/quantumsw/wrap/pytest_run.py \
        -p no:cacheprovider -o addopts= -v --tb=short --rootdir=$CX $CX/examples
    $Q/tools/openfermion_batch.sh
    $Q/tools/plcirq_batch.sh
    $Q/tools/build_qec.sh     # then copy stimcirq/ and stimflow/ from $Q/build into R/home/quantumsw/qecsite
    # data: python3 -I $Q/tools/httpzip.py extract \
    #   https://zenodo.org/records/13273331/files/google_105Q_surface_code_d3_d5_d7.zip R/home/quantumsw/willow < $Q/willow_members.txt
    $Q/tools/recirq_batch.sh
    $Q/tools/qdk_batch.sh     # skips programs that already have results: remove $Q/runs/qdk-* for a fresh run
    $Q/tools/qdk_slow.sh
    $Q/tools/both.sh repro-setfsuid /home/quantumsw/repro/setfsuid.py
    python3 -I $Q/tools/summarize.py          # the tables above

One run by hand (ounce-core):

    cd $R/home/quantumsw/work && env -i PYTHONPATH=/home/quantumsw/site OPENBLAS_NUM_THREADS=1 \
      PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1 MPLBACKEND=Agg MPLCONFIGDIR=/home/quantumsw/mplconfig HOME=/tmp LC_ALL=C.UTF-8 \
      $E/ounce-main run-elf --root=$R --inherit-env --max-insns=10000000000000 \
      $R/usr/bin/python3.12 -- /home/quantumsw/wrap/seeded.py <guest script>

Each `Q/runs/<name>/` holds `cmd`, both outputs, exit codes with times, and ounce-core's JSON report.
`Q` is in the session scratchpad and can be cleared by a reboot; copy it elsewhere to keep it.

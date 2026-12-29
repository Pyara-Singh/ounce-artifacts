# ounce-core against real Arm chips, 29 December 2026

Run logs of `nightly-fuzz.yml` on GitHub's `ubuntu-24.04-arm` runner. Each random word runs on the chip and in
ounce-core on Tier-3 and Tier-4 (`default` also compares the engines with the interpreter); registers, flags and,
where there is one, the data window are compared. Chip part `0xd49` is Neoverse-N2 and `0xd84` Neoverse-V3.

- ounce-core `5e143e780914a3c8f1a21966c4c794f9527008ec` (`main`): every run except the one below.
- ounce-core `58e26e51c0e2ac3988c4539c82f25584609a070d`: the run with the fix ([#1741](https://github.com/hffgzktbcc-blip/ounce-core/pull/1741)).

| Family, seed, words | Chip | Words the chip ran | Result | Log |
|---|---|---|---|---|
| sve, 20261229, 1,000,000 (before the fix) | V3 | 505,566 | **1 mismatch**: `SQDMULH` on 64-bit lanes | [log](sve-seed20261229-1m-before-fix-run52461308985.log) |
| sve, 4, 250,000 (before the fix) | N2 | 126,451 | **1 mismatch**: `SQRDMULH` on 64-bit lanes | [log](sve-seed4-250000-before-fix-run52462302261.log) |
| sve, 20261229, 1,000,000 (with the fix) | N2 | 505,566 | all match | [log](sve-seed20261229-1m-fixed-run52465814288.log) |
| sve, 1, 250,000 | N2 | 126,110 | all match | [log](sve-seed1-250000-run52462299895.log) |
| sve, 20261213, 5,000 | N2 | 2,515 | all match | [log](sve-seed20261213-5000-run52461303780.log) |
| default, 20261229, 1,000,000 | N2 | 401,869 | all match | [log](default-seed20261229-1m-run52464556176.log) |
| mem, 20261229, 1,000,000 | N2 | 653,207 | 612,836 match; 40,371 fault on both | [log](mem-seed20261229-1m-run52464558781.log) |
| atomic, 20261229, 1,000,000 | V3 | 493,758 | 456,956 match; 36,802 fault on both | [log](atomic-seed20261229-1m-run52464564157.log) |
| excl, 20261229, 1,000,000 | N2 | 1,250,000 cases | 1,169,827 match; 80,173 fault on both | [log](excl-seed20261229-1m-run52464566831.log) |
| branch, 20261229, 1,000,000 | N2 | 813,316 | all match | [log](branch-seed20261229-1m-run52464569387.log) |
| int, 20261229, 1,000,000 | N2 | 350,297 | 348,458 match, 0 mismatches; **1,839 refused** (the run fails) | [log](int-seed20261229-1m-run52464561364.log) |

The 1,839 refused integer words are memory-tagging instructions (`ADDG`, `SUBG`, `IRG`, `GMI`, `SUBP`, `SUBPS`), which
ounce-core does not implement. That was checked separately by listing the same seed's refused words under QEMU, not
from this log, which shows only examples.

[run.sh](run.sh) repeats the runs on an AArch64 Linux machine. It was smoke-tested only under QEMU 8.2.2 with 2,000
words a family: no mismatches there, but a few `default`, `int` and `excl` words differ from ounce-core in ways these
chip logs do not show, so it exits 1 under QEMU. It has not been run on a chip itself. The exclusive-fault probe that
the workflow also runs for `excl` is not in it.

Limits: 128-bit vectors only; random single instructions, not programs.

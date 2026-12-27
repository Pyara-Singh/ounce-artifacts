# The same ten libraries with Tier-4 compiling later, 27 December 2026

The programs and `bench-vs-qemu` workflow of [`../2026-12-27/`](../2026-12-27/RESULTS.md), run again on the change that makes
`run-elf --cpu=tier4` translate a block after 1024 entries instead of 64 (run 52091424529, ounce-core `3dbe2e517a6708b9f5786f5a8755705953ff270f`). Median of 3
runs, start-up included. The figure beside each engine is its time divided by qemu's on the same machine: above 1x is
slower.

## x86-64 (AMD EPYC 7763, qemu 10.2.1)

| program | qemu (ms) | interpreter | tier3 | tier4 |
| --- | --- | --- | --- | --- |
| xxhash | 12 | 1.12x | 1.09x | 4.02x |
| lz4 | 10 | 8.75x | 5.44x | 17.84x |
| sqlite | 147 | 8.79x | 7.02x | 24.78x |
| lua | 106 | 12.28x | 9.30x | 19.19x |
| zlib | 219 | 33.47x | 20.91x | 21.80x |
| cjson | 58 | 21.04x | 14.82x | 50.54x |
| quickjs | 3222 | 20.16x | 12.62x | 8.01x |
| wasm3 | 472 | 13.07x | 10.91x | 8.19x |
| monocypher | 393 | 50.10x | 29.44x | 21.90x |
| blake3 | 21 | 10.25x | 8.25x | 45.82x |

## arm64 (Neoverse-V3, qemu 8.2.2)

`nce` is `--cpu=native`, which runs the program's own instructions on the processor. It is not in the release binaries.

| program | qemu (ms) | interpreter | tier3 | tier4 | nce |
| --- | --- | --- | --- | --- | --- |
| xxhash | 8 | 1.27x | 1.18x | 4.22x | 0.62x |
| lz4 | 7 | 12.78x | 9.47x | 16.85x | 0.82x |
| sqlite | 89 | 11.89x | 8.93x | 26.74x | 0.23x |
| lua | 61 | 22.15x | 17.67x | 22.38x | 0.20x |
| zlib | 166 | 46.14x | 34.18x | 17.39x | 0.58x |
| cjson | 38 | 26.88x | 18.47x | 48.30x | 0.32x |
| quickjs | 1920 | 35.58x | 25.92x | 8.09x | 0.12x |
| wasm3 | 251 | 25.11x | 20.94x | 9.67x | **failed** |
| monocypher | 246 | 69.31x | 42.45x | 21.48x | 0.38x |
| blake3 | 14 | 11.22x | 8.52x | 43.54x | 0.43x |

## Tier-4 against Tier-3, before and after

The two runs landed on different processors (x86-64: AMD EPYC 9V45, then AMD EPYC 7763; arm64:
Neoverse-N2, then Neoverse-V3), so their raw times do not compare. This table divides Tier-4's time by Tier-3's
from the same run; the change does not touch Tier-3. Above 1.00 means Tier-4 is slower than Tier-3.

| program | x86-64 at 64 | x86-64 at 1024 | arm64 at 64 | arm64 at 1024 |
| --- | --- | --- | --- | --- |
| xxhash | 27.74 | 3.68 | 26.80 | 3.58 |
| lz4 | 5.60 | 3.28 | 4.30 | 1.78 |
| sqlite | 6.29 | 3.53 | 6.19 | 2.99 |
| lua | 4.15 | 2.06 | 3.21 | 1.27 |
| zlib | 1.42 | 1.04 | 0.99 | 0.51 |
| cjson | 4.36 | 3.41 | 4.42 | 2.62 |
| quickjs | 0.75 | 0.64 | 0.51 | 0.31 |
| wasm3 | 1.04 | 0.75 | 0.78 | 0.46 |
| monocypher | 1.12 | 0.74 | 0.86 | 0.51 |
| blake3 | 13.60 | 5.55 | 15.38 | 5.11 |

## What this shows

- Tier-4 improved against Tier-3 on all ten programs on both machines, and printed the same output as before.
- Tier-3, the default, is still faster than Tier-4 on most: Tier-4 is ahead on 3 of ten on x86-64
  (quickjs, wasm3, monocypher) and 4 on arm64 (zlib, quickjs, wasm3, monocypher).
- qemu is still faster than ounce-core's emulating engines on every program.
- wasm3 under native mode on arm64 failed again, for the reason given in the earlier folder. Every other engine and
  program printed the same output as the reference.

Full tables with memory use and output hashes are in `x86-64/RESULTS.md` and `arm64/RESULTS.md`; every timed run is
in `results.json`. The workflow reports its source tree as dirty. `run.sh` repeats the timing on your own machine.
Shared cloud runners: treat small differences as noise.

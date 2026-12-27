# ounce-core beside qemu-aarch64, 27 December 2026

Ten open-source libraries built as static AArch64 Linux programs and run on GitHub's runners by ounce-core's own
`bench-vs-qemu` workflow (run 52083893454, ounce-core `34bfb98d9f3381445710b7c71141f7a34265072a`). Median of 3 runs, start-up
included. The figure beside each engine is its time divided by qemu's on the same machine: above 1x is slower.

## x86-64 (AMD EPYC 9V45, qemu 10.2.1)

| program | qemu (ms) | interpreter | tier3 | tier4 |
| --- | --- | --- | --- | --- |
| xxhash | 10 | 1.10x | 1.05x | 29.16x |
| lz4 | 9 | 7.85x | 5.26x | 29.45x |
| sqlite | 114 | 8.25x | 6.37x | 40.01x |
| lua | 77 | 12.83x | 9.85x | 40.86x |
| zlib | 179 | 31.11x | 21.06x | 30.01x |
| cjson | 45 | 20.92x | 14.55x | 63.44x |
| quickjs | 2348 | 19.73x | 12.83x | 9.62x |
| wasm3 | 341 | 13.41x | 10.82x | 11.27x |
| monocypher | 265 | 53.57x | 29.27x | 32.77x |
| blake3 | 15 | 9.70x | 7.71x | 104.84x |

## arm64 (Neoverse-N2, qemu 8.2.2)

`nce` is `--cpu=native`: the program's own instructions run on the processor, so it is not emulation. It is not in
the release binaries.

| program | qemu (ms) | interpreter | tier3 | tier4 | nce |
| --- | --- | --- | --- | --- | --- |
| xxhash | 11 | 1.26x | 1.12x | 29.91x | 0.72x |
| lz4 | 10 | 10.52x | 7.10x | 30.55x | 0.91x |
| sqlite | 120 | 10.72x | 7.31x | 45.30x | 0.23x |
| lua | 82 | 18.81x | 13.40x | 43.06x | 0.20x |
| zlib | 194 | 43.61x | 28.99x | 28.82x | 0.59x |
| cjson | 51 | 22.67x | 14.45x | 63.86x | 0.33x |
| quickjs | 2476 | 30.37x | 19.98x | 10.23x | 0.11x |
| wasm3 | 331 | 21.69x | 16.30x | 12.71x | **failed** |
| monocypher | 309 | 63.05x | 34.71x | 29.84x | 0.39x |
| blake3 | 20 | 9.74x | 7.26x | 111.74x | 0.52x |

## What this shows

- **qemu is faster than ounce-core's emulating engines on every program**, from about the same (xxhash) to tens of
  times faster.
- **Tier-4 is usually the slowest engine** on these short programs, because compiling costs more than it saves. It
  is ahead of Tier-3 only on the longer-running ones (quickjs; on arm64 also wasm3 and monocypher).
- **Native mode on arm64 is faster than qemu** on the nine programs it ran correctly.
- **One failure:** wasm3 under native mode on arm64 exited 1 in all 3 runs with output that differs from the real
  processor's. Every other engine and program printed the same output as the reference.

## Why wasm3 failed

Found afterwards, on x86-64, with an arm64 build of the same commit run under qemu 8.2.2: it printed the same wrong
output hash as the Arm runner. Native mode gives `mmap` one fixed 1 GiB address range. wasm3 reserves at least 8 GiB
of untouched address space for a module's memory, so every attempt is refused and it stops with
`memory allocation failed`. With the range temporarily widened to 2 TiB in a local build, the output matched the
reference exactly (sha256 `33536c8f3564`). The change was not kept.

Full tables with memory use and output hashes are in `x86-64/RESULTS.md` and `arm64/RESULTS.md`; every timed run is
in `results.json`. The workflow reports its source tree as dirty. `run.sh` repeats the timing on your own machine. Shared cloud runners: treat small differences as
noise.

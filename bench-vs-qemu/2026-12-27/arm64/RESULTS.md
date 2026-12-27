# ounce-core vs native and qemu-aarch64

- Host: Neoverse-N2 (Linux 7.0.0-1020-azure aarch64)
- Commit: `34bfb98d9f3381445710b7c71141f7a34265072a` (dirty tree)
- Tools: ounce-core 1.3.0; qemu: qemu-aarch64 version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20); zig 0.17.1
- Runs per cell: 3; time is the median wall clock (includes startup and ELF load); RSS is the peak over runs.
- Parity: FAILED, see below. Reference per workload: native, else qemu-aarch64, else interpreter.
- "vs native" and "vs qemu" are engine time ÷ that engine's time: above 1× is slower, below 1× is faster. "—" means that engine did not run on this host.
- Fallbacks: the Tier-4 report's `silent_fallback` flag, summed over runs. Engines share one decoder, so agreement is regression evidence, not proof.

## xxhash

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 2.6 | 272 | 1.00× | 0.23× | — | `9be43696766c` |
| qemu | 11.2 | 8808 | 4.31× | 1.00× | — | `9be43696766c` |
| interpreter | 14.1 | 8228 | 5.42× | 1.26× | — | `9be43696766c` |
| tier3 | 12.5 | 8612 | 4.81× | 1.12× | — | `9be43696766c` |
| tier4 | 335 | 17780 | 128.85× | 29.91× | 0 | `9be43696766c` |
| nce | 8.1 | 11292 | 3.12× | 0.72× | — | `9be43696766c` |

## lz4

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 2.6 | 272 | 1.00× | 0.27× | — | `e0c701319fea` |
| qemu | 9.8 | 8876 | 3.77× | 1.00× | — | `e0c701319fea` |
| interpreter | 103.1 | 8612 | 39.65× | 10.52× | — | `e0c701319fea` |
| tier3 | 69.6 | 8868 | 26.77× | 7.10× | — | `e0c701319fea` |
| tier4 | 299.4 | 18808 | 115.15× | 30.55× | 0 | `e0c701319fea` |
| nce | 8.9 | 12196 | 3.42× | 0.91× | — | `e0c701319fea` |

## sqlite

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 6.7 | 1432 | 1.00× | 0.06× | — | `4b638a3694b0` |
| qemu | 119.6 | 15300 | 17.85× | 1.00× | — | `4b638a3694b0` |
| interpreter | 1282.5 | 23792 | 191.42× | 10.72× | — | `4b638a3694b0` |
| tier3 | 874.6 | 28588 | 130.54× | 7.31× | — | `4b638a3694b0` |
| tier4 | 5417.8 | 64160 | 808.63× | 45.30× | 0 | `4b638a3694b0` |
| nce | 28.1 | 26468 | 4.19× | 0.23× | — | `4b638a3694b0` |

## lua

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 7.1 | 440 | 1.00× | 0.09× | — | `5860b58673a9` |
| qemu | 81.6 | 11840 | 11.49× | 1.00× | — | `5860b58673a9` |
| interpreter | 1534.9 | 12668 | 216.18× | 18.81× | — | `5860b58673a9` |
| tier3 | 1093.3 | 15304 | 153.99× | 13.40× | — | `5860b58673a9` |
| tier4 | 3513.7 | 38688 | 494.89× | 43.06× | 0 | `5860b58673a9` |
| nce | 16.6 | 15136 | 2.34× | 0.20× | — | `5860b58673a9` |

## zlib

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 47.5 | 588 | 1.00× | 0.24× | — | `c0099818ea2b` |
| qemu | 193.9 | 9468 | 4.08× | 1.00× | — | `c0099818ea2b` |
| interpreter | 8456.6 | 9208 | 178.03× | 43.61× | — | `c0099818ea2b` |
| tier3 | 5620.3 | 10868 | 118.32× | 28.99× | — | `c0099818ea2b` |
| tier4 | 5589.1 | 36220 | 117.67× | 28.82× | 0 | `c0099818ea2b` |
| nce | 113.9 | 12748 | 2.40× | 0.59× | — | `c0099818ea2b` |

## cjson

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 7.2 | 768 | 1.00× | 0.14× | — | `b423301436cf` |
| qemu | 51.2 | 9796 | 7.11× | 1.00× | — | `b423301436cf` |
| interpreter | 1160.9 | 9588 | 161.24× | 22.67× | — | `b423301436cf` |
| tier3 | 739.7 | 11032 | 102.74× | 14.45× | — | `b423301436cf` |
| tier4 | 3269.5 | 30116 | 454.10× | 63.86× | 0 | `b423301436cf` |
| nce | 16.9 | 13220 | 2.35× | 0.33× | — | `b423301436cf` |

## quickjs

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 226.6 | 2364 | 1.00× | 0.09× | — | `32d233961e26` |
| qemu | 2475.7 | 16032 | 10.93× | 1.00× | — | `32d233961e26` |
| interpreter | 75181.3 | 28312 | 331.78× | 30.37× | — | `32d233961e26` |
| tier3 | 49457.9 | 34928 | 218.26× | 19.98× | — | `32d233961e26` |
| tier4 | 25319.7 | 82656 | 111.74× | 10.23× | 0 | `32d233961e26` |
| nce | 269.7 | 26084 | 1.19× | 0.11× | — | `32d233961e26` |

## wasm3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 23.9 | 1204 | 1.00× | 0.07× | — | `33536c8f3564` |
| qemu | 330.7 | 13776 | 13.84× | 1.00× | — | `33536c8f3564` |
| interpreter | 7173 | 14664 | 300.13× | 21.69× | — | `33536c8f3564` |
| tier3 | 5391.9 | 15976 | 225.60× | 16.30× | — | `33536c8f3564` |
| tier4 | 4204.2 | 34996 | 175.91× | 12.71× | 0 | `33536c8f3564` |
| nce | 11.6 | 15308 | 0.49× | 0.04× | — | `3cd99689d7de` |

## monocypher

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 88.2 | 272 | 1.00× | 0.29× | — | `475443527521` |
| qemu | 308.9 | 8924 | 3.50× | 1.00× | — | `475443527521` |
| interpreter | 19476.3 | 10460 | 220.82× | 63.05× | — | `475443527521` |
| tier3 | 10722.2 | 11860 | 121.57× | 34.71× | — | `475443527521` |
| tier4 | 9216.1 | 70160 | 104.49× | 29.84× | 0 | `475443527521` |
| nce | 119.3 | 12452 | 1.35× | 0.39× | — | `475443527521` |

## blake3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 3.1 | 272 | 1.00× | 0.16× | — | `2cf6540d03d3` |
| qemu | 19.7 | 8920 | 6.35× | 1.00× | — | `2cf6540d03d3` |
| interpreter | 191.8 | 8228 | 61.87× | 9.74× | — | `2cf6540d03d3` |
| tier3 | 143.1 | 8740 | 46.16× | 7.26× | — | `2cf6540d03d3` |
| tier4 | 2201.2 | 45112 | 710.06× | 111.74× | 0 | `2cf6540d03d3` |
| nce | 10.3 | 11556 | 3.32× | 0.52× | — | `2cf6540d03d3` |

## Parity failures

- wasm3/nce: 3 run(s) exited non-zero
- wasm3/nce: stdout sha256 differs from native reference (33536c8f3564a8fcac47f5dc30b440cf3c2690136dc59575dfa7f379611e678a)

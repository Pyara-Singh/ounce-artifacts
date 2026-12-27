# ounce-core vs native and qemu-aarch64

- Host: Neoverse-V3 (Linux 7.0.0-1020-azure aarch64)
- Commit: `3dbe2e517a6708b9f5786f5a8755705953ff270f` (dirty tree)
- Tools: ounce-core 1.3.0; qemu: qemu-aarch64 version 8.2.2 (Debian 1:8.2.2+ds-0ubuntu1.20); zig 0.17.1
- Runs per cell: 3; time is the median wall clock (includes startup and ELF load); RSS is the peak over runs.
- Parity: FAILED, see below. Reference per workload: native, else qemu-aarch64, else interpreter.
- "vs native" and "vs qemu" are engine time ÷ that engine's time: above 1× is slower, below 1× is faster. "—" means that engine did not run on this host.
- Fallbacks: the Tier-4 report's `silent_fallback` flag, summed over runs. Engines share one decoder, so agreement is regression evidence, not proof.

## xxhash

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 1.2 | 272 | 1.00× | 0.15× | — | `9be43696766c` |
| qemu | 7.8 | 8940 | 6.50× | 1.00× | — | `9be43696766c` |
| interpreter | 9.9 | 8100 | 8.25× | 1.27× | — | `9be43696766c` |
| tier3 | 9.2 | 8484 | 7.67× | 1.18× | — | `9be43696766c` |
| tier4 | 32.9 | 16400 | 27.42× | 4.22× | 0 | `9be43696766c` |
| nce | 4.8 | 11352 | 4.00× | 0.62× | — | `9be43696766c` |

## lz4

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 1.5 | 272 | 1.00× | 0.21× | — | `e0c701319fea` |
| qemu | 7.3 | 8872 | 4.87× | 1.00× | — | `e0c701319fea` |
| interpreter | 93.3 | 8484 | 62.20× | 12.78× | — | `e0c701319fea` |
| tier3 | 69.1 | 8740 | 46.07× | 9.47× | — | `e0c701319fea` |
| tier4 | 123 | 17584 | 82.00× | 16.85× | 0 | `e0c701319fea` |
| nce | 6 | 12260 | 4.00× | 0.82× | — | `e0c701319fea` |

## sqlite

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 4.6 | 1432 | 1.00× | 0.05× | — | `4b638a3694b0` |
| qemu | 89.4 | 15292 | 19.43× | 1.00× | — | `4b638a3694b0` |
| interpreter | 1062.7 | 23664 | 231.02× | 11.89× | — | `4b638a3694b0` |
| tier3 | 798.5 | 28428 | 173.59× | 8.93× | — | `4b638a3694b0` |
| tier4 | 2390.6 | 60028 | 519.70× | 26.74× | 0 | `4b638a3694b0` |
| nce | 20.4 | 26404 | 4.43× | 0.23× | — | `4b638a3694b0` |

## lua

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 5.1 | 440 | 1.00× | 0.08× | — | `5860b58673a9` |
| qemu | 61.3 | 11844 | 12.02× | 1.00× | — | `5860b58673a9` |
| interpreter | 1357.7 | 12540 | 266.22× | 22.15× | — | `5860b58673a9` |
| tier3 | 1083 | 15172 | 212.35× | 17.67× | — | `5860b58673a9` |
| tier4 | 1372 | 37340 | 269.02× | 22.38× | 0 | `5860b58673a9` |
| nce | 12 | 15132 | 2.35× | 0.20× | — | `5860b58673a9` |

## zlib

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 42.4 | 584 | 1.00× | 0.25× | — | `c0099818ea2b` |
| qemu | 166.3 | 9464 | 3.92× | 1.00× | — | `c0099818ea2b` |
| interpreter | 7672.9 | 9080 | 180.96× | 46.14× | — | `c0099818ea2b` |
| tier3 | 5684.4 | 10676 | 134.07× | 34.18× | — | `c0099818ea2b` |
| tier4 | 2892.6 | 30396 | 68.22× | 17.39× | 0 | `c0099818ea2b` |
| nce | 95.9 | 13248 | 2.26× | 0.58× | — | `c0099818ea2b` |

## cjson

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 5.6 | 768 | 1.00× | 0.15× | — | `b423301436cf` |
| qemu | 38.2 | 9800 | 6.82× | 1.00× | — | `b423301436cf` |
| interpreter | 1027 | 9456 | 183.39× | 26.88× | — | `b423301436cf` |
| tier3 | 705.5 | 10900 | 125.98× | 18.47× | — | `b423301436cf` |
| tier4 | 1844.9 | 28740 | 329.45× | 48.30× | 0 | `b423301436cf` |
| nce | 12.4 | 13724 | 2.21× | 0.32× | — | `b423301436cf` |

## quickjs

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 176.5 | 2364 | 1.00× | 0.09× | — | `32d233961e26` |
| qemu | 1919.5 | 16036 | 10.88× | 1.00× | — | `32d233961e26` |
| interpreter | 68295.4 | 28180 | 386.94× | 35.58× | — | `32d233961e26` |
| tier3 | 49749.8 | 34800 | 281.87× | 25.92× | — | `32d233961e26` |
| tier4 | 15529.1 | 72216 | 87.98× | 8.09× | 0 | `32d233961e26` |
| nce | 229.5 | 26524 | 1.30× | 0.12× | — | `32d233961e26` |

## wasm3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 16.7 | 1204 | 1.00× | 0.07× | — | `33536c8f3564` |
| qemu | 251.3 | 13800 | 15.05× | 1.00× | — | `33536c8f3564` |
| interpreter | 6309.8 | 14528 | 377.83× | 25.11× | — | `33536c8f3564` |
| tier3 | 5262.7 | 15848 | 315.13× | 20.94× | — | `33536c8f3564` |
| tier4 | 2429.2 | 31796 | 145.46× | 9.67× | 0 | `33536c8f3564` |
| nce | 8 | 15372 | 0.48× | 0.03× | — | `3cd99689d7de` |

## monocypher

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 71.4 | 272 | 1.00× | 0.29× | — | `475443527521` |
| qemu | 245.7 | 8924 | 3.44× | 1.00× | — | `475443527521` |
| interpreter | 17029.8 | 10332 | 238.51× | 69.31× | — | `475443527521` |
| tier3 | 10430.5 | 11732 | 146.09× | 42.45× | — | `475443527521` |
| tier4 | 5278.7 | 62104 | 73.93× | 21.48× | 0 | `475443527521` |
| nce | 93.4 | 12960 | 1.31× | 0.38× | — | `475443527521` |

## blake3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| native | 1.9 | 272 | 1.00× | 0.13× | — | `2cf6540d03d3` |
| qemu | 14.5 | 8924 | 7.63× | 1.00× | — | `2cf6540d03d3` |
| interpreter | 162.7 | 8100 | 85.63× | 11.22× | — | `2cf6540d03d3` |
| tier3 | 123.6 | 8612 | 65.05× | 8.52× | — | `2cf6540d03d3` |
| tier4 | 631.4 | 34892 | 332.32× | 43.54× | 0 | `2cf6540d03d3` |
| nce | 6.3 | 11620 | 3.32× | 0.43× | — | `2cf6540d03d3` |

## Parity failures

- wasm3/nce: 3 run(s) exited non-zero
- wasm3/nce: stdout sha256 differs from native reference (33536c8f3564a8fcac47f5dc30b440cf3c2690136dc59575dfa7f379611e678a)

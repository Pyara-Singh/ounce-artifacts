# ounce-core vs native and qemu-aarch64

- Host: AMD EPYC 7763 64-Core Processor (Linux 7.0.0-1024-azure x86_64)
- Commit: `3dbe2e517a6708b9f5786f5a8755705953ff270f` (dirty tree)
- Tools: ounce-core 1.3.0; qemu: qemu-aarch64 version 10.2.1 (Debian 1:10.2.1+ds-1ubuntu3.4); zig 0.17.1
- Runs per cell: 3; time is the median wall clock (includes startup and ELF load); RSS is the peak over runs.
- Parity: every stdout SHA-256 matched the reference. Reference per workload: native, else qemu-aarch64, else interpreter.
- "vs native" and "vs qemu" are engine time ÷ that engine's time: above 1× is slower, below 1× is faster. "—" means that engine did not run on this host.
- Fallbacks: the Tier-4 report's `silent_fallback` flag, summed over runs. Engines share one decoder, so agreement is regression evidence, not proof.

## xxhash

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 12.1 | 7296 | — | 1.00× | — | `9be43696766c` |
| interpreter | 13.6 | 9468 | — | 1.12× | — | `9be43696766c` |
| tier3 | 13.2 | 9668 | — | 1.09× | — | `9be43696766c` |
| tier4 | 48.6 | 18892 | — | 4.02× | 0 | `9be43696766c` |

## lz4

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 10.5 | 7520 | — | 1.00× | — | `e0c701319fea` |
| interpreter | 91.9 | 9664 | — | 8.75× | — | `e0c701319fea` |
| tier3 | 57.1 | 9708 | — | 5.44× | — | `e0c701319fea` |
| tier4 | 187.3 | 20560 | — | 17.84× | 0 | `e0c701319fea` |

## sqlite

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 146.6 | 13776 | — | 1.00× | — | `4b638a3694b0` |
| interpreter | 1289.3 | 24940 | — | 8.79× | — | `4b638a3694b0` |
| tier3 | 1028.6 | 29388 | — | 7.02× | — | `4b638a3694b0` |
| tier4 | 3633 | 63588 | — | 24.78× | 0 | `4b638a3694b0` |

## lua

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 106.1 | 10424 | — | 1.00× | — | `5860b58673a9` |
| interpreter | 1302.9 | 13868 | — | 12.28× | — | `5860b58673a9` |
| tier3 | 986.2 | 16200 | — | 9.30× | — | `5860b58673a9` |
| tier4 | 2036.4 | 40632 | — | 19.19× | 0 | `5860b58673a9` |

## zlib

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 218.9 | 8184 | — | 1.00× | — | `c0099818ea2b` |
| interpreter | 7326.6 | 10216 | — | 33.47× | — | `c0099818ea2b` |
| tier3 | 4576.4 | 11912 | — | 20.91× | — | `c0099818ea2b` |
| tier4 | 4772 | 37084 | — | 21.80× | 0 | `c0099818ea2b` |

## cjson

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 58.3 | 8280 | — | 1.00× | — | `b423301436cf` |
| interpreter | 1226.8 | 10572 | — | 21.04× | — | `b423301436cf` |
| tier3 | 863.8 | 11924 | — | 14.82× | — | `b423301436cf` |
| tier4 | 2946.4 | 33552 | — | 50.54× | 0 | `b423301436cf` |

## quickjs

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 3221.7 | 14780 | — | 1.00× | — | `32d233961e26` |
| interpreter | 64959.3 | 29296 | — | 20.16× | — | `32d233961e26` |
| tier3 | 40650.6 | 35896 | — | 12.62× | — | `32d233961e26` |
| tier4 | 25816.6 | 77644 | — | 8.01× | 0 | `32d233961e26` |

## wasm3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 472.5 | 10592 | — | 1.00× | — | `33536c8f3564` |
| interpreter | 6175.3 | 15696 | — | 13.07× | — | `33536c8f3564` |
| tier3 | 5155.9 | 16788 | — | 10.91× | — | `33536c8f3564` |
| tier4 | 3871 | 35164 | — | 8.19× | 0 | `33536c8f3564` |

## monocypher

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 392.8 | 7560 | — | 1.00× | — | `475443527521` |
| interpreter | 19677.5 | 11364 | — | 50.10× | — | `475443527521` |
| tier3 | 11563.2 | 12776 | — | 29.44× | — | `475443527521` |
| tier4 | 8604.1 | 69948 | — | 21.90× | 0 | `475443527521` |

## blake3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 21.2 | 7412 | — | 1.00× | — | `2cf6540d03d3` |
| interpreter | 217.3 | 9280 | — | 10.25× | — | `2cf6540d03d3` |
| tier3 | 174.9 | 9792 | — | 8.25× | — | `2cf6540d03d3` |
| tier4 | 971.4 | 38104 | — | 45.82× | 0 | `2cf6540d03d3` |

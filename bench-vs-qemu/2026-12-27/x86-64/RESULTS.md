# ounce-core vs native and qemu-aarch64

- Host: AMD EPYC 9V45 96-Core Processor (Linux 7.0.0-1024-azure x86_64)
- Commit: `34bfb98d9f3381445710b7c71141f7a34265072a` (dirty tree)
- Tools: ounce-core 1.3.0; qemu: qemu-aarch64 version 10.2.1 (Debian 1:10.2.1+ds-1ubuntu3.4); zig 0.17.1
- Runs per cell: 3; time is the median wall clock (includes startup and ELF load); RSS is the peak over runs.
- Parity: every stdout SHA-256 matched the reference. Reference per workload: native, else qemu-aarch64, else interpreter.
- "vs native" and "vs qemu" are engine time ÷ that engine's time: above 1× is slower, below 1× is faster. "—" means that engine did not run on this host.
- Fallbacks: the Tier-4 report's `silent_fallback` flag, summed over runs. Engines share one decoder, so agreement is regression evidence, not proof.

## xxhash

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 9.7 | 7292 | — | 1.00× | — | `9be43696766c` |
| interpreter | 10.7 | 9212 | — | 1.10× | — | `9be43696766c` |
| tier3 | 10.2 | 9472 | — | 1.05× | — | `9be43696766c` |
| tier4 | 282.9 | 20748 | — | 29.16× | 0 | `9be43696766c` |

## lz4

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 8.8 | 7516 | — | 1.00× | — | `e0c701319fea` |
| interpreter | 69.1 | 9388 | — | 7.85× | — | `e0c701319fea` |
| tier3 | 46.3 | 9688 | — | 5.26× | — | `e0c701319fea` |
| tier4 | 259.2 | 21620 | — | 29.45× | 0 | `e0c701319fea` |

## sqlite

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 113.6 | 13776 | — | 1.00× | — | `4b638a3694b0` |
| interpreter | 937.2 | 24632 | — | 8.25× | — | `4b638a3694b0` |
| tier3 | 723.1 | 29304 | — | 6.37× | — | `4b638a3694b0` |
| tier4 | 4544.8 | 70216 | — | 40.01× | 0 | `4b638a3694b0` |

## lua

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 76.9 | 10428 | — | 1.00× | — | `5860b58673a9` |
| interpreter | 986.7 | 13684 | — | 12.83× | — | `5860b58673a9` |
| tier3 | 757.4 | 16164 | — | 9.85× | — | `5860b58673a9` |
| tier4 | 3142.3 | 43216 | — | 40.86× | 0 | `5860b58673a9` |

## zlib

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 179.4 | 8124 | — | 1.00× | — | `c0099818ea2b` |
| interpreter | 5581.5 | 10112 | — | 31.11× | — | `c0099818ea2b` |
| tier3 | 3778.3 | 11616 | — | 21.06× | — | `c0099818ea2b` |
| tier4 | 5383.5 | 42680 | — | 30.01× | 0 | `c0099818ea2b` |

## cjson

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 45.3 | 8280 | — | 1.00× | — | `b423301436cf` |
| interpreter | 947.7 | 10488 | — | 20.92× | — | `b423301436cf` |
| tier3 | 658.9 | 11896 | — | 14.55× | — | `b423301436cf` |
| tier4 | 2873.9 | 36528 | — | 63.44× | 0 | `b423301436cf` |

## quickjs

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 2347.9 | 14784 | — | 1.00× | — | `32d233961e26` |
| interpreter | 46332.6 | 29200 | — | 19.73× | — | `32d233961e26` |
| tier3 | 30115.6 | 35692 | — | 12.83× | — | `32d233961e26` |
| tier4 | 22596.7 | 92164 | — | 9.62× | 0 | `32d233961e26` |

## wasm3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 341.3 | 10724 | — | 1.00× | — | `33536c8f3564` |
| interpreter | 4578 | 15692 | — | 13.41× | — | `33536c8f3564` |
| tier3 | 3693.1 | 16760 | — | 10.82× | — | `33536c8f3564` |
| tier4 | 3846.5 | 39336 | — | 11.27× | 0 | `33536c8f3564` |

## monocypher

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 264.6 | 7564 | — | 1.00× | — | `475443527521` |
| interpreter | 14175.5 | 11380 | — | 53.57× | — | `475443527521` |
| tier3 | 7745.3 | 12808 | — | 29.27× | — | `475443527521` |
| tier4 | 8669.7 | 78908 | — | 32.77× | 0 | `475443527521` |

## blake3

| Engine | Median ms | Peak RSS KB | vs native | vs qemu | Tier-4 fallbacks | stdout SHA-256 (first 12) |
| :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| qemu | 15.4 | 7408 | — | 1.00× | — | `2cf6540d03d3` |
| interpreter | 149.4 | 9152 | — | 9.70× | — | `2cf6540d03d3` |
| tier3 | 118.7 | 9688 | — | 7.71× | — | `2cf6540d03d3` |
| tier4 | 1614.6 | 48936 | — | 104.84× | 0 | `2cf6540d03d3` |

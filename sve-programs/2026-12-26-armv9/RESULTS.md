# SVE programs built for Armv9-A, by gcc and clang

lz4, zstd, zlib (minigzip), xxHash, SQLite and Lua, built statically from the commits pinned in ounce-core's
docs/verify/differential.json, then run natively on an Arm runner and under ounce-core, comparing exit status and
output byte for byte. ounce-core Actions run 51962274442, 26 December 2026.

| built with | for | comparisons | differed | file |
| --- | --- | --- | --- | --- |
| gcc 13.3.0 | armv8.2-a+sve | 36 | 0 | [results-gcc-armv8.2-a-sve.md](results-gcc-armv8.2-a-sve.md) |
| gcc 13.3.0 | armv9-a | 36 | 0 | [results-gcc-armv9-a.md](results-gcc-armv9-a.md) |
| clang 18.1.3 | armv9-a | 36 | 0 | [results-clang-armv9-a.md](results-clang-armv9-a.md) |

The reference chip (CPU part 0xd49, Neoverse N2) is 128 bits wide. The 256 rows show ounce-core's experimental
256-bit mode giving the same output as that chip; no 256-bit chip ran them.

The clang build is why this run exists: clang emits the SVE `ADR` instruction for Armv9-A, which ounce-core did not
run before ounce-core pull request #1691: in a local run against QEMU, two of the 36 comparisons failed without it.

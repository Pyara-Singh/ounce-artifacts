# Google's surface-code data, decoded again inside ounce-core (26 Dec 2026)

Agent run on an x86-64 Linux container. Not an independent reproduction, not a new scientific result, and no quantum
hardware was used here: it decodes shots that Google recorded on its chip in 2021 and published.

## What was done

PyMatching 2.4.0 decoded 70 surface-code experiments (distance 3 and 5, rounds 1, 5, 9, 13, 17, 21, 25, both bases),
3,500,000 recorded shots, three times: inside ounce-core, under qemu-aarch64, and natively on x86-64. The rule in
rule.md was written before anything was decoded (sha256 6cf22972f5f4de7a2fc0 begins it).

ounce-core was built from commit 65369cb7709803513a0faf1ade4acb6662561844.

## Result 1: the emulator agrees

The three outputs are the same file, byte for byte: 596,711 bytes, sha256 422100b7b783d990edab begins it
(predictions_and_report.txt). No crash.

The raw measurements in the archive also give its detection events and observable flips for all 3,500,000 shots, with
0 differences (raw_data_check.txt, ounce-core and qemu identical).

## Result 2: the published PyMatching predictions are not reproduced shot for shot

| Comparison with the archive's PyMatching predictions | Verdict | Numbers |
|---|---|---|
| Shot by shot | no match | 5,320 of 3,500,000 differ (0.152 %); 38 of 70 experiments exact |
| Error count per experiment | 41 of 70 equal | totals 984,416 here, 984,594 published; largest gap 0.575 binomial standard errors |
| Error per cycle, distance 3 | match | 4.0267 % here, 4.0268 % published |
| Error per cycle, distance 5 | no match (mark 0.001 points) | 4.3399 % here, 4.3526 % published |

In the differing shots the published answer is not the lowest-weight correction on the graph that PyMatching 2.4.0
builds from the published error model: 5,307 are strictly heavier, 13 within 0.001, none lighter (tie.txt). A second
method without PyMatching's solver (shortest paths and blossom matching, 60 of the shots) agrees (optimum_check.txt).

**The cause is not shown.** The archive's notes give no PyMatching version. An older, approximate or differently
weighted decoder is one possibility; it was not tested, because the rule allows no other version to make numbers agree.
This says nothing against the paper's conclusions: its headline numbers come from other decoders, below.

## The paper's numbers from the published predictions

Fitting the archive's published predictions over all 130 surface-code experiments, with no decoding, gives the paper's
tensor-network and belief-matching error per cycle within its stated uncertainty (paper_numbers.txt). With plain or
correlated matching, distance 5 comes out worse than distance 3.

## Speed

| CPU time, main run | seconds |
|---|---|
| native x86-64 | 30 |
| qemu-aarch64 | 374 |
| ounce-core Tier-3 | 3,806 |

ounce-core is about 10 times slower than qemu here. That is a finding about the emulator, not about the data.

## Run it again

    ./run.sh OUNCE_CORE SYSROOT SITE WORK

run.sh downloads the archive, decodes under ounce-core (about an hour) and under qemu-aarch64 if installed, and compares
with predictions_and_report.txt. SITE must hold the AArch64 packages. stim and PyMatching have no AArch64 wheels, so
build_aarch64.sh cross-compiles them; the source and header folders it reads were prepared by hand, with every download
pinned in sha256-downloads.txt. run.sh was checked on two of the 70 experiments before this folder was filed.

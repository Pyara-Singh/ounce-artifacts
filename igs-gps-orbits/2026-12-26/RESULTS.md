# Where will a GPS satellite be? Orbits from real tracking data

## What was done
For each of 32 GPS satellites, `orbit.py` fits an orbit to one day of tracking (17 December 2026), predicts the
next two days, and compares the prediction with where the satellite was then tracked (18 and 19 December).
Gravity is EGM96 to degree and order 4, plus the Sun, the Moon and the push of sunlight (one fitted factor).

## How good the prediction is
Over 32 satellites, in metres:

| | median | best | worst |
| --- | --- | --- | --- |
| fit to day 1 (RMS) | 32.6 | 27.9 (G20) | 37.2 (G03) |
| largest error on day 2 | 116.0 | 64.0 (G14) | 157.1 (G20) |
| largest error on day 3 | 212.6 | 66.2 (G14) | 321.5 (G29) |

A GPS satellite is about 26,600 km from the Earth's centre.

## What matters (G01, largest error over day 1)
| Forces included | off by up to |
| --- | --- |
| a perfectly round Earth alone | 12,675 m |
| and the Earth's bulge (J2) | 1,426 m |
| and Earth's gravity to 4x4 | 1,636 m |
| and the Sun and the Moon | 312 m |
| and the push of sunlight (all) | 43 m |

Every row starts from the position and velocity fitted with all forces, so it shows what leaving a force out costs,
not how well a simpler model could do with its own fit. That is also why a row can be worse than the one above it.

## Does the emulator compute the same numbers?
Each output line ends in a hash of every computed position, so identical lines mean identical results.

| Run | Satellites compared | Result |
| --- | --- | --- |
| native x86-64, Python 3.13.18 | 32 (the recorded values, `native_x86_64.txt`) | |
| `qemu-aarch64` 8.2.2, aarch64 Python 3.12.3 | G07, G13, G19, G25, G31 | identical |
| `ounce-core` Tier-3, commit 65369cb7709803513a0faf1ade4acb6662561844, on x86-64 | 32 (`ounce_tier3.txt`) | identical |
| native and `ounce-core` on an Arm64 machine (GitHub `ubuntu-24.04-arm`, run 52002415975) | G01, G07 | identical |

The 32 `ounce-core` lines come from four runs: the first two were stopped by a time limit after 13 satellites each,
and the other six were run afterwards. The Arm64 runner has a different build of `python3.12` than the one recorded.

## Limits
- The input orbits are IGS's solutions computed from ground-station tracking, not the raw ranges.
- No polar motion, tides or relativity, and one constant sunlight factor per satellite.
- Three days of one constellation. It is not a claim about other orbits or dates.
- This is a teaching-sized model. Professional orbit software reaches centimetres.

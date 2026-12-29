# v1.2.0 and v1.3.0 timed on the same programs, 29 December 2026

The two published Linux x86-64 downloads, run alternately three times each; [timings.log](timings.log) gives medians
from [vsbench.py](vsbench.py). Both versions gave the same result every time.

- ounce-core `34b35a8030961b5bde128d48a4b17fbac0e35396` is v1.2.0.
- ounce-core `a2daaf766ff9a34dc95bc1edd39648f0b2c46c50` is v1.3.0.

| Program | v1.2.0 | v1.3.0 |
|---|---|---|
| TinyCC compiling itself, Tier-3 (default) | 3.91 s | 3.28 s |
| Same, Tier-4 | 12.46 s | 11.33 s |
| Same, interpreter | 4.46 s | 4.28 s |
| once_cell 1.21.4 `get_or_init_stress` (1,000 threads), Tier-3 | 58.88 s | 19.31 s |

A first run the same day gave 3.86/3.12, 12.34/11.09, 4.41/4.37 and 59.49/19.25 s.

Workloads: `tcc.elf` sha256 `5e6e47bd1da36d10dff0d1dec57758a917c5dd32272ece37708cce99123d7e6a`, built by `scripts/reproduce.sh tcc`;
the once_cell test binary sha256 `a3c78bbb44b574406ac0cb64abfd74569ae4be75c96635ab20bba87777df9506`, built for
`aarch64-unknown-linux-musl` and run with `RUST_MIN_STACK=262144`, because its 2 MiB default stacks exceed
`run-elf`'s 1 GiB `mmap` limit.

Limits: one x86-64 container (Intel Xeon, 2.10 GHz, 4 cores), two programs. Other programs may gain more, less or nothing.

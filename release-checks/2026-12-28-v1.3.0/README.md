# The v1.3.0 download reproduces the three recorded results

28 December 2026, after `v1.3.0` was published. `scripts/reproduce.sh` fetched the release's Linux x86-64 archive of
ounce-core v1.3.0 (commit `a2daaf766ff9a34dc95bc1edd39648f0b2c46c50`) and ran three checks on the interpreter, Tier-3
and Tier-4. The script itself is from ounce-core commit `3368938b5a8776ae31f6ba7b77ed4680545a56ba`, which pointed it at
v1.3.0; the expected hashes did not change from v1.2.0.

| Check | Result | Log |
|---|---|---|
| `paper`: Paper Check RECOVERY | MATCH, output sha256 `dd769a0d…` | [paper.log](paper.log) |
| `sgp4`: 407 real Space-Track element sets, 6 runs | MATCH, output sha256 `530a725b…` | [sgp4.log](sgp4.log) |
| `tcc`: TinyCC compiling itself | MATCH, object sha256 `f45e541e…` | [tcc.log](tcc.log) |

[SHA256SUMS](SHA256SUMS) is the release's own file for its archives and SBOMs.

Limits: the machine was an x86-64 Linux container, not Arm hardware, so no run here was compared with a chip; the
logs say so. The reference is the recorded hash. MATCH says the download gives the same bytes as before, not that the
paper is right. The paper's age-adjusted headline was not checked.

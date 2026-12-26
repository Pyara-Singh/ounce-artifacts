# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 22ac83fb9ec4836aba7f222ab8638f6a4c197ef6
environment: ubuntu-24.04-arm CI runner (image 20261213.212.1, Neoverse N2 with 128-bit SVE, run 51962274442), rustc 1.101.0, program commits pinned in ounce-core docs/verify/differential.json
hardware: both
rerun: OUNCE_CORE=target/release/ounce-core CC=clang MARCH=armv9-a bash scripts/verify/sve_programs.sh

# The run built GitHub's test merge (cf106a91c78b1406a97cd238ce781d37310a1512) of that commit into ounce-core 6453f8e8dd7a72434811c6e2cec2dafe690ba68e, which each results file names.

# Provenance

# The four fields of the rerunnability invariant; see RERUNNABILITY.md at the repository root.

runner-commit: 65369cb7709803513a0faf1ade4acb6662561844
environment: x86-64 Linux container; guest Ubuntu 24.04 arm64 root with python3.12 3.12.3; qemu-aarch64 8.2.2; guest packages numpy 1.26.4, scipy 1.17.1, networkx 3.7, matplotlib 3.11.2, and stim 1.16.0 and PyMatching 2.4.0 cross-compiled with clang 18.1.3 (-O3 -ffp-contract=off); downloads pinned in sha256-downloads.txt
hardware: emulated
rerun: ./run.sh "$OUNCE_CORE" "$SYSROOT" "$SITE" "$WORK"

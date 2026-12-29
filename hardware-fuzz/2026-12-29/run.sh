#!/usr/bin/env bash
# Repeat these comparisons on an AArch64 Linux machine with 128-bit SVE, where the chip is the reference.
# Needs git, a C compiler and cargo. Exit 0 means every family matched.
#   ./run.sh [ounce-core commit]     default: the commit with the SQDMULH fix
# Smoke test elsewhere (a different reference, not the chip):
#   CC=aarch64-linux-gnu-gcc STATIC=-static EMU="qemu-aarch64 -cpu neoverse-n2,sve-default-vector-length=16" WORDS=2000 ./run.sh
set -u
commit=${1:-58e26e51c0e2ac3988c4539c82f25584609a070d}
d=$(mktemp -d)
git clone -q https://github.com/hffgzktbcc-blip/ounce-core.git "$d/ounce-core" || exit 2
cd "$d/ounce-core" || exit 2
git fetch -q origin refs/pull/1741/head || exit 2
git checkout -q "$commit" || exit 2
cargo build -q --release --locked --features native-jit || exit 2
${CC:-cc} -O1 ${STATIC:-} -o fuzz_host docs/verify/insn-fuzzer/fuzz_host.c || exit 2
bin=target/release/ounce-core
export OUNCE_TIER4_THRESHOLD=64
rc=0
while read -r family seed words; do
  words=${WORDS:-$words}
  echo "== family=$family seed=$seed words=$words"
  if [ "$family" = default ]; then "$bin" fuzz-replay --engine-vs-engine --seed "$seed" --count "$words" --show 10 || rc=1; fi
  for engine in tier3 tier4; do
    echo "== host vs $engine"
    ${EMU:-} ./fuzz_host --family "$family" --seed "$seed" --count "$words" < /dev/null | "$bin" fuzz-replay --engine "$engine" --show 10 - || rc=1
  done
done <<'RUNS'
sve 20261213 5000
sve 1 250000
sve 4 250000
sve 20261229 1000000
default 20261229 1000000
mem 20261229 1000000
int 20261229 1000000
atomic 20261229 1000000
excl 20261229 1000000
branch 20261229 1000000
RUNS
exit "$rc"

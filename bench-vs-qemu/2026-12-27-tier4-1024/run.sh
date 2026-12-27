#!/bin/sh
# Times the same programs again at the same ounce-core commit: ./run.sh [ounce-core checkout]
# Needs git, a Rust toolchain, qemu-aarch64 and zig 0.17.1. It leaves the checkout detached at that commit.
set -eu
dir=${1:-ounce-core}
[ -d "$dir" ] || git clone https://github.com/hffgzktbcc-blip/ounce-core "$dir"
cd "$dir"
git checkout --detach 3dbe2e517a6708b9f5786f5a8755705953ff270f
features=native-jit
if [ "$(uname -m)" = aarch64 ]; then features="nce native-jit"; fi
cargo build --release --locked --features "$features"
OUNCE_CORE="${CARGO_TARGET_DIR:-$PWD/target}/release/ounce-core" scripts/bench/vs_qemu.sh --out-dir "$PWD/bench-out" \
  --runs "${RUNS:-3}" --workloads "${WORKLOADS:-xxhash,lz4,sqlite,lua,zlib,cjson,quickjs,wasm3,monocypher,blake3}"

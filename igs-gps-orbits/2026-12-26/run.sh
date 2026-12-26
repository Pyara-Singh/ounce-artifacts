#!/usr/bin/env bash
# Rerun igs-gps-orbits/2026-12-26: download three days of IGS GPS orbits and the EGM96 gravity file, check them,
# run orbit.py natively and under ounce-core, and compare each line with the recorded results.
#
# Required:
#   OUNCE_CORE=/path/to/ounce-core    (release build of commit 65369cb7)
# On an Ubuntu 24.04 arm64 machine that is all: the guest uses the machine's own files.
# Anywhere else also set:
#   SYSROOT=/path/to/root             (an Ubuntu 24.04 arm64 root with python3.12)
# Optional: SATS=G01,G07 (default: all 32; all of them take about two hours and more under ounce-core)
set -euo pipefail
HERE=$(cd "$(dirname "$0")" && pwd)
OC=${OUNCE_CORE:?set OUNCE_CORE to an ounce-core binary}
SYSROOT=${SYSROOT:-/}
SATS=${SATS:-$(seq -f 'G%02g' -s, 1 32)}
WORK=${WORK:-$(mktemp -d "${TMPDIR:-/tmp}/igs-gps-orbits.XXXXXX")}

# STAGE is where the guest's files go, GUEST is the same place as the guest names it
if [ "$SYSROOT" = / ]; then
  [ "$(uname -m)" = aarch64 ] || { echo "set SYSROOT: this is not an arm64 machine" >&2; exit 2; }
  # not under /tmp: the guest has its own /tmp
  STAGE="$HERE/.stage"
  GUEST="$STAGE"
else
  STAGE="$SYSROOT/home/igs-gps-orbits"
  GUEST=/home/igs-gps-orbits
fi
PY="${SYSROOT%/}/usr/bin/python3.12"
echo "77832184a9edb53ff4ad1610b22239791a593307586fce3594daaf748f74ad66  $PY" | sha256sum -c - >/dev/null 2>&1 ||
  echo "note: $PY is not the build the results were recorded with; a difference below may come from that" >&2

DATA="$STAGE/data"
mkdir -p "$DATA" "$WORK"
cp "$HERE/orbit.py" "$STAGE/orbit.py"

fetch() { # url sha256 name
  [ -f "$DATA/$3" ] || curl -fsSL --max-time 600 -o "$DATA/$3" "$1"
  echo "$2  $DATA/$3" | sha256sum -c - >/dev/null || { echo "sha256 mismatch: $3" >&2; exit 1; }
}
BKG=https://igs.bkg.bund.de/root_ftp/IGS/products/2449
for f in \
  "351 efb5534f9536e9436b89142f2392f29d9711b53f3c1243bf2d8ef9509cdeafd1" \
  "352 ba94fa98fbf64e7548e93b51f3789d4a5c63a4d87a20352a6dd822575dd85cf4" \
  "353 26d2dfa75e11cbe5d3039f0520e48640a3ae096d2b19c3f3e32eac08da66a633"; do
  read -r day sum <<<"$f"
  name="IGS0OPSRAP_2026${day}0000_01D_15M_ORB.SP3.gz"
  fetch "$BKG/$name" "$sum" "$name"
done
fetch https://icgem.gfz.de/getmodel/gfc/971b0a3b49a497910aad23cd85e066d4cd9af0aeafe7ce6301a696bed8570be3/EGM96.gfc \
  5247a9e9c316dd2c8f8fd491d53be0e163cb5cb3676b021754240cc9e44cb43b EGM96.gfc

fail=0
compare() { # label output
  n=0
  while IFS= read -r line; do
    n=$((n + 1))
    grep -qxF -- "$line" "$HERE/native_x86_64.txt" || { echo "$1 DIFFERS: ${line%% *}" >&2; fail=1; }
  done < <(grep '^G' "$2")
  want=$(awk -F, '{print NF}' <<<"$SATS")
  [ "$n" = "$want" ] || { echo "$1: $n lines for $want satellites" >&2; fail=1; }
  echo "$1: compared $n satellite lines"
}

python3 -I "$HERE/orbit.py" "$DATA" --sats "$SATS" >"$WORK/native.txt"
compare native "$WORK/native.txt"
ounce() {
  env -i PATH=/usr/bin LC_ALL=C.UTF-8 "$OC" run-elf --root="$SYSROOT" --max-insns=10000000000000 "$PY" -- \
    -I "$GUEST/orbit.py" "$GUEST/data" "$@"
}
ounce --sats "$SATS" >"$WORK/ounce.txt"
compare ounce-core "$WORK/ounce.txt"
# for G01, also how far off the orbit is when parts of the physics are left out
python3 -I "$HERE/orbit.py" "$DATA" --sats G01 --what-matters >"$WORK/native_what_matters.txt"
ounce --sats G01 --what-matters >"$WORK/ounce_what_matters.txt"
for f in native_what_matters ounce_what_matters; do
  if diff "$HERE/what_matters_G01.txt" "$WORK/$f.txt" >&2; then echo "$f: same as recorded"; else fail=1; fi
done
echo "outputs in $WORK"
exit "$fail"

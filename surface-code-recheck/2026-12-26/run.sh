#!/usr/bin/env bash
# Decodes Google's published surface-code shots (Zenodo 6804040) under ounce-core, and under qemu-aarch64 if it is
# installed, and compares the outputs with each other and with the recorded one.
#
#   ./run.sh OUNCE_CORE SYSROOT SITE WORK [LIST]
#
#   OUNCE_CORE  the ounce-core binary
#   SYSROOT     an AArch64 Ubuntu 24.04 root with python3.12
#   SITE        a folder inside SYSROOT with numpy 1.26.4, scipy 1.17.1, networkx 3.7, matplotlib 3.11.2, stim 1.16.0
#               and PyMatching 2.4.0 for AArch64 (PyPI has no AArch64 wheels for the last two: build_aarch64.sh)
#   WORK        a folder inside SYSROOT for the data and outputs
#   LIST        experiment names, one a line (default tier3.txt, the 70 of the recorded run; about 1 hour)
set -euo pipefail
[ $# -ge 4 ] || { sed -n '2,/^set -euo/p' "$0" | sed '$d;s/^# \{0,1\}//'; exit 2; }
here=$(cd "$(dirname "$0")" && pwd)
oc=$(cd "$(dirname "$1")" && pwd)/$(basename "$1")
root=$(cd "$2" && pwd)
site=$(cd "$3" && pwd)
mkdir -p "$4"
work=$(cd "$4" && pwd)
list=${5:-$here/tier3.txt}
case $site in "$root"/*) ;; *) echo "SITE must be inside SYSROOT" >&2; exit 2 ;; esac
case $work in "$root"/*) ;; *) echo "WORK must be inside SYSROOT" >&2; exit 2 ;; esac

zip=$work/google_qec3v5_experiment_data.zip
[ -f "$zip" ] || curl -sSf -A generic-client -o "$zip" \
  https://zenodo.org/api/records/6804040/files/google_qec3v5_experiment_data.zip/content
grep ' dl-data/google_qec3v5_experiment_data.zip$' "$here/sha256-downloads.txt" | sed "s| dl-data/| |" | (cd "$work" && sha256sum -c -)

mkdir -p "$work/src" "$work/data" "$work/mpl"
cp "$here/decode.py" "$here/analyze.py" "$work/src/"
cp "$list" "$work/src/list.txt"
python3 -I "$here/extract.py" "$zip" "$work/data" "$list" circuit_ideal.stim circuit_detector_error_model.dem \
  detection_events.b8 obs_flips_actual.01 obs_flips_predicted_by_pymatching.01 \
  obs_flips_predicted_by_correlated_matching.01 obs_flips_predicted_by_belief_matching.01 \
  obs_flips_predicted_by_tensor_network_contraction.01

guest=${work#"$root"}
vars=(PYTHONPATH="${site#"$root"}" PYTHONHASHSEED=0 OPENBLAS_NUM_THREADS=1 MPLCONFIGDIR=/tmp/mpl HOME=/tmp)
cd "$work"
env -i "${vars[@]}" "$oc" run-elf --root="$root" --inherit-env --max-insns=10000000000000 "$root/usr/bin/python3.12" -- \
  -B "$guest/src/decode.py" "$guest/data" "$guest/src/list.txt" > ounce.stdout
echo "ounce-core: $(sha256sum < ounce.stdout | cut -d' ' -f1)"
if command -v qemu-aarch64 > /dev/null; then
  env -i "${vars[@]}" MPLCONFIGDIR="$work/mpl" PYTHONPATH="$site" "$(command -v qemu-aarch64)" -L "$root" \
    "$root/usr/bin/python3.12" -B "$work/src/decode.py" "$work/data" "$work/src/list.txt" > qemu.stdout
  cmp ounce.stdout qemu.stdout && echo "ounce-core and qemu-aarch64: identical"
fi
if cmp -s "$list" "$here/tier3.txt"; then
  cmp ounce.stdout "$here/predictions_and_report.txt" && echo "same as the recorded run"
fi

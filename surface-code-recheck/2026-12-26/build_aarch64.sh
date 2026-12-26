#!/bin/bash
# Cross-compile stim 1.16.0 and PyMatching 2.4.0 for aarch64 cp312 (PyPI has no
# aarch64 Linux wheels for either). One compile job at a time. Nothing from the
# source packages' own build scripts is executed.
set -euo pipefail
Q=${Q:?the folder holding src-untrusted/ and build-hdrs/}
SRC=$Q/src-untrusted
HDR=$Q/build-hdrs/usr
OBJ=$Q/build-obj
SITE=${SITE:?where the guest packages go, inside the arm64 root}
SYSLIB=${SYSLIB:?usr/lib/aarch64-linux-gnu of the arm64 root}
STIM=$SRC/stim-1.16.0
LIBSTIM=$SRC/Stim-1320ad7eac7de34d2e9c70daa44fbc6d84174450
PM=$SRC/pymatching-2.4.0
EXT=.cpython-312-aarch64-linux-gnu.so

mkdir -p "$OBJ/lib" "$SITE/stim" "$SITE/pymatching"
ln -sf "$SYSLIB/libstdc++.so.6" "$OBJ/lib/libstdc++.so"

COMMON=(--target=aarch64-linux-gnu -std=c++20 -O3 -g0 -DNDEBUG -fPIC -fvisibility=hidden
  -fno-strict-aliasing -ffp-contract=off -nostdinc++
  -isystem "$HDR/aarch64-linux-gnu/include/c++/13"
  -isystem "$HDR/aarch64-linux-gnu/include/c++/13/aarch64-linux-gnu"
  -isystem "$HDR/aarch64-linux-gnu/include/c++/13/backward"
  -isystem "$HDR/include/python3.12" -isystem "$HDR/include")

compile() { # outdir srcroot relpath flags...
  local out=$1 root=$2 rel=$3; shift 3
  local o="$out/${rel//\//_}.o"
  if [ ! -f "$o" ]; then
    (cd "$root" && nice clang++ "${COMMON[@]}" "$@" -c "$rel" -o "$o")
  fi
}
link() { # output objdir
  nice clang++ --target=aarch64-linux-gnu -shared -fPIC -O3 -s -L"$OBJ/lib" "$2"/*.o -o "$1"
}

# --- stim python extension (source list = what stim's setup.py globs) ---
mkdir -p "$OBJ/march" "$OBJ/polyfill"
STIMFLAGS=(-DVERSION_INFO=1.16.0 -I"$SRC/pybind11-2.11.1/pybind11/include" -Isrc)
for f in $(cd $STIM && find src -name 'march.pybind.cc' | sort); do compile "$OBJ/march" "$STIM" "$f" "${STIMFLAGS[@]}"; done
for f in $(cd $STIM && find src -name '*.cc' ! -name '*.test.cc' ! -name '*.perf.cc' ! -name 'main.cc' ! -name 'march.pybind.cc' | sort); do
  compile "$OBJ/polyfill" "$STIM" "$f" "${STIMFLAGS[@]}" -DSTIM_PYBIND11_MODULE_NAME=_stim_polyfill
done
link "$SITE/stim/_detect_machine_architecture$EXT" "$OBJ/march"
link "$SITE/stim/_stim_polyfill$EXT" "$OBJ/polyfill"
cp "$STIM"/glue/python/src/stim/*.py "$SITE/stim/"
echo "stim built"

# --- pymatching extension (libstim at the commit pymatching pins) ---
mkdir -p "$OBJ/pm"
PMFLAGS=(-I"$PM/pybind11/include" -I"$PM/src" -I"$LIBSTIM/src")
while read -r f; do [ -n "$f" ] && compile "$OBJ/pm" "$LIBSTIM" "$f" -Isrc; done < "$LIBSTIM/file_lists/source_files_no_main"
PM_NO_MAIN=$(sed -n '/^set(SOURCE_FILES_NO_MAIN/,/^ *)/p' "$PM/CMakeLists.txt" | grep -o 'src/[^ )]*\.cc')
PM_PY=$(sed -n '/^set(PYTHON_API_FILES/,/^ *)/p' "$PM/CMakeLists.txt" | grep -o 'src/[^ )]*\.cc')
for f in $PM_NO_MAIN $PM_PY; do compile "$OBJ/pm" "$PM" "$f" "${PMFLAGS[@]}"; done
link "$SITE/pymatching/_cpp_pymatching$EXT" "$OBJ/pm"
cp "$PM"/src/pymatching/*.py "$SITE/pymatching/"
echo "pymatching built"

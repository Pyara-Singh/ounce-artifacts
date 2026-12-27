#!/bin/bash
# Cross-compile stim 1.16.0 and pymatching 2.4.0 (no aarch64 wheels on PyPI) from their unchanged sources,
# one compiler at a time, without running their setup.py / CMake.
set -e
Q=$Q
B=$Q/build; X=$B/cross/usr
OUT=$R/home/quantumsw/qecsite
S=$B/stim/stim-1.16.0; PM=$B/pymatching/pymatching-2.4.0
PS=$(ls -d $B/stim-pm/Stim-1320ad7eac7de34d2e9c70daa44fbc6d84174450)
PB=$B/pybind11-2.11/pybind11/include   # stim/pyproject.toml: pybind11~=2.11.1
CXX="aarch64-linux-gnu-gcc-13 -B$X/libexec/gcc-cross/aarch64-linux-gnu/13/ -x c++ -nostdinc++ -isystem $X/aarch64-linux-gnu/include/c++/13 -isystem $X/aarch64-linux-gnu/include/c++/13/aarch64-linux-gnu -isystem $X/include/python3.12 -isystem $X/include -std=c++20 -fPIC -fno-strict-aliasing -fwrapv -DNDEBUG -O3 -g0"
LINK="aarch64-linux-gnu-gcc-13 -shared"
# The unpacked dev package's libstdc++.so symlink dangles, so $STDCXX silently linked libstdc++.a. Two static copies in one
# process clash (UNIQUE locale-facet ids) and crash on any engine. Link the guest's shared runtime instead.
STDCXX=$R/usr/lib/aarch64-linux-gnu/libstdc++.so.6
compile() {  # outdir root extra-flags files...
  local od=$1 root=$2 extra=$3; shift 3
  for f in "$@"; do
    o=$od/$(echo ${f#$root/} | tr / _).o
    if [ ! -f $o ]; then nice -n 5 $CXX $extra -I $root/src -c $f -o $o.tmp || { echo COMPILE-FAILED $f; exit 1; }; mv $o.tmp $o; fi
  done
}
mkdir -p $B/obj/stim $B/obj/march $B/obj/pm $B/obj/pmstim $OUT/stim $OUT/pymatching
# stim python module (setup.py: all src/**/*.cc minus tests, perf, main, march)
FILES=$(cd $S && find src -name '*.cc' ! -name '*.test.cc' ! -name '*.perf.cc' ! -name main.cc ! -name march.pybind.cc | sort)
compile $B/obj/stim $S "-I $PB -DVERSION_INFO=1.16.0 -DSTIM_PYBIND11_MODULE_NAME=_stim_polyfill" $(for f in $FILES; do echo $S/$f; done)
echo stim-objects-done
compile $B/obj/march $S "-I $PB -DVERSION_INFO=1.16.0" $S/src/stim/py/march.pybind.cc
SUF=.cpython-312-aarch64-linux-gnu.so
$LINK $B/obj/stim/*.o -o $OUT/stim/_stim_polyfill$SUF $STDCXX -lm
$LINK $B/obj/march/*.o -o $OUT/stim/_detect_machine_architecture$SUF $STDCXX -lm
cp $S/glue/python/src/stim/*.py $OUT/stim/
echo stim-done
# libstim as PyMatching's CMake builds it (pinned commit, no machine flags on aarch64)
compile $B/obj/pmstim $PS "" $(while read f; do [ -n "$f" ] && echo $PS/$f; done < $PS/file_lists/source_files_no_main)
echo libstim-done
PMFILES="$(sed -n '/^set(SOURCE_FILES_NO_MAIN/,/)/p' $PM/CMakeLists.txt | grep '\.cc') $(sed -n '/^set(PYTHON_API_FILES/,/)/p' $PM/CMakeLists.txt | grep '\.cc')"
compile $B/obj/pm $PM "-I $PS/src -I $PM/pybind11/include -fvisibility=hidden" $(for f in $PMFILES; do echo $PM/$f; done)
rm -f $B/obj/libstim.a; aarch64-linux-gnu-ar rcs $B/obj/libstim.a $B/obj/pmstim/*.o
$LINK $B/obj/pm/*.o $B/obj/libstim.a -o $OUT/pymatching/_cpp_pymatching$SUF $STDCXX -lm -pthread
cp $PM/src/pymatching/*.py $OUT/pymatching/
echo pymatching-done

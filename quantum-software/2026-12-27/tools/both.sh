#!/bin/bash
# usage: both.sh NAME [guest python args...]   (env: PP = guest PYTHONPATH, ENGINES, EXTRA = extra VAR=x)
Q=$Q
R=$R
name=$1; shift
d=$Q/runs/$name; mkdir -p $d
E=(env -i PYTHONPATH=${PP:-/home/quantumsw/site} OPENBLAS_NUM_THREADS=1 PYTHONHASHSEED=0 PYTHONDONTWRITEBYTECODE=1
   MPLBACKEND=Agg MPLCONFIGDIR=/home/quantumsw/mplconfig HOME=/tmp LC_ALL=C.UTF-8 $EXTRA)
for eng in ${ENGINES:-qemu ounce}; do
  s=$(date +%s.%N)
  if [ $eng = qemu ]; then
    (cd $R/home/quantumsw/work && "${E[@]}" timeout ${LIMIT:-3600} /usr/bin/qemu-aarch64 -cpu ${QCPU:-max,pauth-impdef=on,sve=off} -L $R $R/usr/bin/python3.12 "$@" </dev/null >$d/qemu.out 2>$d/qemu.err)
  else
    (cd $R/home/quantumsw/work && "${E[@]}" timeout ${LIMIT:-3600} $E/ounce-main run-elf --root=$R --inherit-env --max-insns=10000000000000 --report-json=$d/ounce.json $R/usr/bin/python3.12 -- "$@" </dev/null >$d/ounce.out 2>$d/ounce.err)
  fi
  rc=$?; e=$(date +%s.%N)
  echo "$rc $(echo "$e - $s" | bc)" > $d/$eng.rc
done
printf '%q ' "$@" > $d/cmd
if [ -f $d/qemu.rc ] && [ -f $d/ounce.rc ]; then
  so=same; cmp -s $d/qemu.out $d/ounce.out || so=DIFF
  se=same; cmp -s $d/qemu.err <(grep -v '^\[run-elf\] engine=' $d/ounce.err) || se=DIFF
  insns=$(python3 -I -c 'import json,sys; j=json.load(open(sys.argv[1])); print(j["insns_executed"], j["stop_kind"])' $d/ounce.json 2>/dev/null)
  echo "$name qemu_rc=$(cut -d' ' -f1 $d/qemu.rc) ounce_rc=$(cut -d' ' -f1 $d/ounce.rc) stdout=$so($(wc -c <$d/qemu.out)B) stderr=$se qemu_s=$(cut -d' ' -f2 $d/qemu.rc) ounce_s=$(cut -d' ' -f2 $d/ounce.rc) insns=$insns"
fi

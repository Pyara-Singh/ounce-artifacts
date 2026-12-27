#!/bin/bash
# QDK's own Q# samples, unchanged, on both engines. Telemetry off. Resumable: skips programs already in runs/.
Q=$Q
S=/home/quantumsw/src/qdk/qdk-45be30b8b5f23d1fad0850a39faef6c9d09e31be/samples
R=$R
export PP=/home/quantumsw/qdksite
export EXTRA="QDK_PYTHON_TELEMETRY=none QSHARP_PYTHON_TELEMETRY=none"
export LIMIT=900
one() { n=qdk-$(echo ${1#$S/} | tr / - | sed 's/\.qs$//'); [ -f $Q/runs/$n/ounce.rc ] && return; $Q/tools/both.sh $n /home/quantumsw/wrap/qdk_run.py $1; }
for f in $R$S/getting_started/*.qs $R$S/algorithms/*.qs $R$S/algorithms/Ising/*.qs $R$S/language/*.qs; do one ${f#$R}; done
one $S/algorithms/MajoranaQubits
one $S/language/MultiFileProject
echo BATCH-DONE

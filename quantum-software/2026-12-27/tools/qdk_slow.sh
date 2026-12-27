#!/bin/bash
# The two QDK samples that exceeded the 900 s limit of qdk_batch.sh.
Q=$Q
S=$(ls -d $R/home/quantumsw/src/qdk/*/samples); S=${S#$R}
export PP=/home/quantumsw/qdksite LIMIT=3600
TEL="QDK_PYTHON_TELEMETRY=none QSHARP_PYTHON_TELEMETRY=none"
EXTRA="$TEL" $Q/tools/both.sh qdk-algorithms-Shor /home/quantumsw/wrap/qdk_run.py $S/algorithms/Shor.qs
EXTRA="$TEL QSHOTS=2" $Q/tools/both.sh qdk-algorithms-SimpleVQE /home/quantumsw/wrap/qdk_run.py $S/algorithms/SimpleVQE.qs
echo BATCH-DONE

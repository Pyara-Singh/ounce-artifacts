#!/bin/bash
Q=$Q
. $Q/tools/env.sh
W=/home/quantumsw/wrap/seeded.py
$Q/tools/both.sh plcirq-usage $W /home/quantumsw/wrap/plcirq_usage.py
# the project's own test suite (the qsim files fail to import on both: qsimcirq has no aarch64 wheel)
$Q/tools/both.sh plcirq-tests $W /home/quantumsw/wrap/pytest_run.py -p no:cacheprovider --continue-on-collection-errors -v --tb=line --rootdir=$PL $PL/tests
echo BATCH-DONE

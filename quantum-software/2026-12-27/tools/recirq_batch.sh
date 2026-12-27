#!/bin/bash
Q=$Q
. $Q/tools/env.sh
W=/home/quantumsw/wrap/seeded.py
export PP=$RQ:/home/quantumsw/qecsite:/home/quantumsw/site
$Q/tools/both.sh recirq-willow-lambda $W /home/quantumsw/wrap/willow_lambda.py
$Q/tools/both.sh recirq-willow-decode-d3d5 $W /home/quantumsw/wrap/willow_decode.py d3_at_q4_5,d5_at_q4_7
$Q/tools/both.sh recirq-willow-decode-d7 $W /home/quantumsw/wrap/willow_decode.py d7_at_q6_7
echo BATCH-DONE

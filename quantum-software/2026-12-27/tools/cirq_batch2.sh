#!/bin/bash
Q=$Q
. $Q/tools/env.sh
W=/home/quantumsw/wrap/seeded.py
X=$CX/examples
$Q/tools/both.sh cirq-quantum_teleportation $W $X/quantum_teleportation.py
$Q/tools/both.sh cirq-phase_estimator $W $X/phase_estimator.py
$Q/tools/both.sh cirq-shor-naive $W $X/shor.py 15
$Q/tools/both.sh cirq-shor-quantum $W $X/shor.py 15 --order_finder=quantum
$Q/tools/both.sh cirq-quantum_volume $W $X/advanced/quantum_volume.py --num_qubits=4 --depth=4 --num_circuits=1 --seed=1
EXTRA=QFIGS=1 $Q/tools/both.sh cirq-heatmaps-figs $W $X/heatmaps.py
EXTRA=QFIGS=1 $Q/tools/both.sh cirq-qubit_characterizations-figs $W $X/qubit_characterizations_example.py
$Q/tools/both.sh cirq-two_qubit_gate_compilation $W $X/two_qubit_gate_compilation.py
echo BATCH-DONE

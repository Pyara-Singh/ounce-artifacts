#!/bin/bash
# Cirq's examples/ programs, one at a time, on both engines.
Q=$Q
. $Q/tools/env.sh
W=/home/quantumsw/wrap/seeded.py
X=$CX/examples
for n in bell_inequality bernstein_vazirani deutsch grover quantum_teleportation superdense_coding quantum_fourier_transform simon_algorithm hidden_shift_algorithm bb84 basic_arithmetic phase_estimator noisy_simulation_example shors_code swap_networks qaoa bcs_mean_field hhl magic_square heatmaps direct_fidelity_estimation qubit_characterizations_example two_qubit_gate_compilation; do
  $Q/tools/both.sh cirq-$n $W $X/$n.py
done
$Q/tools/both.sh cirq-shor-naive $W $X/shor.py 15
$Q/tools/both.sh cirq-shor-quantum $W $X/shor.py 15 --order_finder=quantum
$Q/tools/both.sh cirq-quantum_volume $W $X/advanced/quantum_volume.py --num_qubits=4 --depth=4 --num_circuits=1 --seed=1
echo BATCH-DONE

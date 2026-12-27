# Driver for the documented usage in pennylane-cirq's doc/devices/*.rst. The device and circuit code is the
# documentation's; only the print() calls (and a shots run of the same circuit) are added here.
import numpy as np
import pennylane as qml
import cirq

def show(tag, v):
    print(tag, np.asarray(v).tolist())

# doc/devices/simulator.rst
dev = qml.device('cirq.simulator', wires=2)

@qml.qnode(dev)
def circuit(x, y, z):
    qml.RZ(z, wires=[0])
    qml.RY(y, wires=[0])
    qml.RX(x, wires=[0])
    qml.CNOT(wires=[0, 1])
    return qml.expval(qml.PauliZ(wires=1))

show("simulator", circuit(0.2, 0.1, 0.3))
show("simulator grad", qml.grad(circuit)(*qml.numpy.array([0.2, 0.1, 0.3], requires_grad=True)))

qubits = [
    cirq.GridQubit(0, 0),
    cirq.GridQubit(0, 1),
    cirq.GridQubit(1, 0),
    cirq.GridQubit(1, 1),
]
dev = qml.device("cirq.simulator", wires=4, qubits=qubits)
sim = cirq.Simulator()
dev = qml.device("cirq.simulator", wires=2, simulator=sim)

@qml.set_shots(1000)
@qml.qnode(dev)
def sampled(x, y, z):
    qml.RZ(z, wires=[0])
    qml.RY(y, wires=[0])
    qml.RX(x, wires=[0])
    qml.CNOT(wires=[0, 1])
    return qml.expval(qml.PauliZ(wires=1)), qml.var(qml.PauliZ(wires=0)), qml.probs(wires=[0, 1])

for r in sampled(0.2, 0.1, 0.3):
    show("shots", r)

# doc/devices/mixed_simulator.rst
from pennylane_cirq import ops
dev = qml.device('cirq.mixedsimulator', wires=2)

@qml.qnode(dev)
def mixed(x, p, q):
    qml.RX(x, wires=[0])
    ops.BitFlip(p, wires=[0])
    ops.Depolarize(q, wires=[1])
    qml.CNOT(wires=[0, 1])
    return qml.expval(qml.PauliZ(wires=1))

show("mixed", mixed(0.2, 0.1, 0.3))

# doc/devices/pasqal.rst
dev = qml.device("cirq.pasqal", wires=2, control_radius=1.5)
from cirq_pasqal import ThreeDQubit
qubits = [ThreeDQubit(x, y, z)
          for x in range(2)
          for y in range(2)
          for z in range(2)]
dev = qml.device("cirq.pasqal", control_radius = 2., qubits=qubits, wires=len(qubits))

@qml.qnode(dev)
def pasqal(x):
    qml.RX(x, wires=[0])
    qml.CNOT(wires=[0, 1])
    return qml.expval(qml.PauliZ(wires=1))

show("pasqal", pasqal(0.3))

"""BUGGY VARIANT of L1-10 (PennyLane).

Bug: Y and Z axes swapped when building the Bloch vector.
|0> lands on the y axis instead of the north pole.
"""
import numpy as np
import pennylane as qml

PREP = {"0": [], "1": [qml.PauliX], "+": [qml.Hadamard], "-": [qml.PauliX, qml.Hadamard],
        "+i": [qml.Hadamard, qml.S], "-i": [qml.Hadamard, qml.adjoint(qml.S)]}


def _bloch(ops) -> np.ndarray:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        ops()
        return [qml.expval(qml.PauliX(0)), qml.expval(qml.PauliZ(0)), qml.expval(qml.PauliY(0))]  # BUG: Y and Z swapped

    return np.array([float(v) for v in circuit()])


def bloch_vector(state: str) -> np.ndarray:
    def ops():
        for g in PREP[state]:
            g(wires=0)
    return _bloch(ops)


def bloch_vector_angles(theta: float, phi: float) -> np.ndarray:
    def ops():
        qml.RY(theta, wires=0)
        qml.PhaseShift(phi, wires=0)
    return _bloch(ops)


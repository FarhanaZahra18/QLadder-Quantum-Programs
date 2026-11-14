"""BUGGY VARIANT of L1-07 (PennyLane).

Bug: S-dagger is implemented as S (forgot the inverse / dagger).
Sdg|1> should be -i|1> but gives +i|1>. Probabilities are identical, so counts can't catch it.
"""
import numpy as np
import pennylane as qml

GATES = {"S": qml.S, "Sdg": qml.S,  # BUG: should be qml.adjoint(qml.S)
            "T": qml.T, "Tdg": qml.adjoint(qml.T)}


def apply(gate: str, start: str) -> np.ndarray:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        if start == "1":
            qml.PauliX(wires=0)
        elif start == "+":
            qml.Hadamard(wires=0)
        GATES[gate](wires=0)
        return qml.state()

    return np.asarray(circuit())


def probabilities(gate: str, start: str) -> np.ndarray:
    return np.abs(apply(gate, start)) ** 2


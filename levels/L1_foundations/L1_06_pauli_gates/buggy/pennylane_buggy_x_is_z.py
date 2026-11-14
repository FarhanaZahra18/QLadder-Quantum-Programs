"""BUGGY VARIANT of L1-06 (PennyLane).

Bug: "X" is mapped to the Z gate (a typo in the lookup table).
Z|0> = |0>, so "X|0>" wrongly stays |0> instead of becoming |1>.
"""
import numpy as np
import pennylane as qml

GATES = {"X": qml.PauliZ,  # BUG: X mapped to the Z gate
          "Y": qml.PauliY, "Z": qml.PauliZ}


def apply(gate: str, start: str) -> np.ndarray:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        if start == "1":
            qml.PauliX(wires=0)   # prepare |1>
        elif start == "+":
            qml.Hadamard(wires=0) # prepare |+>
        GATES[gate](wires=0)      # apply the Pauli gate
        return qml.state()

    return np.asarray(circuit())


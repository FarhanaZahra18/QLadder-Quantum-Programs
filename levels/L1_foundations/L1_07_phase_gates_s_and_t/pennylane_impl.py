"""L1-07 Phase gates S and T (PennyLane).

S: |1> -> i|1>,  T: |1> -> e^(i*pi/4)|1>.  S-dagger / T-dagger turn the other way.
PennyLane has no separate "Sdg" gate: use qml.adjoint(qml.S).
"""
import numpy as np
import pennylane as qml

GATES = {"S": qml.S, "Sdg": qml.adjoint(qml.S), "T": qml.T, "Tdg": qml.adjoint(qml.T)}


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for g in GATES:
        for s in ("0", "1", "+"):
            print(f"{g:>3}|{s}> = {apply(g, s)}   probabilities {probabilities(g, s)}")

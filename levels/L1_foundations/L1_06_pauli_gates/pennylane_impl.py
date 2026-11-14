"""L1-06 Pauli gates X, Y, Z (PennyLane).

X flips the bit       (|0> <-> |1>)
Z flips the sign      (|1> -> -|1>, leaves |0> alone)
Y does both, with i   (Y = iXZ)
"""
import numpy as np
import pennylane as qml

GATES = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for g in GATES:
        for s in ("0", "1", "+"):
            print(f"{g}|{s}> = {apply(g, s)}")

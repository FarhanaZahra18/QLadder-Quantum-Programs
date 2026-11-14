"""L2-05 Toffoli gate, CCX (PennyLane).

q2 -> q2 XOR (q0 AND q1).  qml.Toffoli(wires=[control1, control2, target]).
"""
import numpy as np
import pennylane as qml


def toffoli_output(b0: int, b1: int, b2: int) -> str:
    dev = qml.device("default.qubit", wires=3)

    @qml.qnode(dev)
    def circuit():
        for q, b in enumerate((b0, b1, b2)):
            if b:
                qml.PauliX(wires=q)
        qml.Toffoli(wires=[0, 1, 2])
        return qml.probs(wires=[0, 1, 2])

    return format(int(np.argmax(circuit())), "03b")


def truth_table() -> dict[str, str]:
    return {f"{a}{b}{c}": toffoli_output(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def quantum_and(a: int, b: int) -> int:
    return int(toffoli_output(a, b, 0)[2])


if __name__ == "__main__":
    print("Truth table (q0 q1 q2 -> out):", truth_table())
    print("AND:", {f"{a} AND {b}": quantum_and(a, b) for a in (0, 1) for b in (0, 1)})

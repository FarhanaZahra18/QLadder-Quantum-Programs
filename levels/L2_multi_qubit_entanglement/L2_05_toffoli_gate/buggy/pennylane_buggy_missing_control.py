"""BUGGY VARIANT of L2-05 (PennyLane).

Bug: one control is missing, so it's a CNOT from qubit 0, not a Toffoli.
The target flips whenever q0 = 1, so "1 AND 0" wrongly gives 1.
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
        qml.CNOT(wires=[0, 2])  # BUG: second control missing, should be qml.Toffoli(wires=[0, 1, 2])
        return qml.probs(wires=[0, 1, 2])

    return format(int(np.argmax(circuit())), "03b")


def truth_table() -> dict[str, str]:
    return {f"{a}{b}{c}": toffoli_output(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)}


def quantum_and(a: int, b: int) -> int:
    return int(toffoli_output(a, b, 0)[2])


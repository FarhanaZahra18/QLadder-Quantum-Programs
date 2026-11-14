"""L2-02 CNOT truth table (PennyLane).

CNOT flips the TARGET only if the CONTROL is 1. PennyLane: qml.CNOT(wires=[control, target]).
PennyLane is already qubit-0-first, so no conversion is needed.
"""
import numpy as np
import pennylane as qml


def _ops(b0: int, b1: int, control: int, target: int) -> None:
    if b0:
        qml.PauliX(wires=0)
    if b1:
        qml.PauliX(wires=1)
    qml.CNOT(wires=[control, target])  # first wire = control, second = target


def cnot_output(b0: int, b1: int, control: int = 0, target: int = 1) -> str:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _ops(b0, b1, control, target)
        return qml.probs(wires=[0, 1])

    return format(int(np.argmax(circuit())), "02b")


def sample(b0: int, b1: int, control: int = 0, target: int = 1, shots: int = 100) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=2, seed=42)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(b0, b1, control, target)
        return qml.counts(wires=[0, 1])

    return {str(k): int(v) for k, v in circuit().items()}


def truth_table(control: int = 0, target: int = 1) -> dict[str, str]:
    return {f"{b0}{b1}": cnot_output(b0, b1, control, target) for b0 in (0, 1) for b1 in (0, 1)}


if __name__ == "__main__":
    print("Input q0q1 -> output, CNOT(control=0, target=1):", truth_table(0, 1))
    print("Input q0q1 -> output, CNOT(control=1, target=0):", truth_table(1, 0))
    print("Sampled, input 10:", sample(1, 0))

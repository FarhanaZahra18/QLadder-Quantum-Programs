"""BUGGY VARIANT of L2-02 (PennyLane).

Bug: control and target swapped in the CNOT call.
Input 10 (q0=1) should give 11, but gives 10; input 01 should stay 01 but gives 11.
"""
import numpy as np
import pennylane as qml


def _ops(b0: int, b1: int, control: int, target: int) -> None:
    if b0:
        qml.PauliX(wires=0)
    if b1:
        qml.PauliX(wires=1)
    qml.CNOT(wires=[target, control])  # BUG: wires swapped, should be [control, target]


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


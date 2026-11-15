"""BUGGY VARIANT of L3-01 (PennyLane).

Bug: the target meant to be |-> is prepared as |+> (the X before H is missing).
|+> is also an eigenstate of X, but with eigenvalue +1, so NO phase is kicked back: the control stays |+>.
No error, no crash: the kickback silently doesn't happen.
"""
import numpy as np
import pennylane as qml

TARGET_PREP = {"0": [], "1": [qml.PauliX], "+": [qml.Hadamard], "-": [qml.Hadamard]}  # BUG: forgot X; this makes |+>, not |->


def _cnot_ops(target: str) -> None:
    qml.Hadamard(wires=0)
    for g in TARGET_PREP[target]:
        g(wires=1)
    qml.CNOT(wires=[0, 1])


def cnot_state(target: str) -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _cnot_ops(target)
        return qml.state()

    return np.asarray(circuit())


def control_flipped(target: str) -> float:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _cnot_ops(target)
        qml.Hadamard(wires=0)
        return qml.probs(wires=0)

    return float(circuit()[1])


def phase_kick(phi: float) -> float:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        qml.PauliX(wires=1)
        qml.ControlledPhaseShift(phi, wires=[0, 1])
        qml.Hadamard(wires=0)
        return qml.probs(wires=0)

    return float(circuit()[1])


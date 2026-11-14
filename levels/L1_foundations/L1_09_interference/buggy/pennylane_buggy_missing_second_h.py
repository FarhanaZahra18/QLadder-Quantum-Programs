"""BUGGY VARIANT of L1-09 (PennyLane).

Bug: the second H is missing, so the two paths never recombine.
Result is always 50/50, whatever the phase: no interference.
"""
import numpy as np
import pennylane as qml


def _ops(phi: float) -> None:
    qml.Hadamard(wires=0)         # split
    qml.PhaseShift(phi, wires=0)  # phase on the |1> path
    # BUG: second H missing, paths never recombine


def p1(phi: float) -> float:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        _ops(phi)
        return qml.probs(wires=0)

    return float(circuit()[1])


def sample(phi: float, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(phi)
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


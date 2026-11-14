"""BUGGY VARIANT of L1-12 (PennyLane).

Bug: the Y-basis rotation forgets S-dagger and only applies H (that's the X basis!).
|+i> should give "0" every time in the Y basis, but gives 50/50.
"""
import numpy as np
import pennylane as qml

PREP = {"0": [], "1": [qml.PauliX], "+": [qml.Hadamard], "-": [qml.PauliX, qml.Hadamard],
        "+i": [qml.Hadamard, qml.S], "-i": [qml.Hadamard, qml.adjoint(qml.S)]}
BASIS_CHANGE = {"Z": [], "X": [qml.Hadamard], "Y": [qml.Hadamard]}  # BUG: forgot S-dagger


def _ops(state: str, basis: str) -> None:
    for g in PREP[state]:
        g(wires=0)
    for g in BASIS_CHANGE[basis]:
        g(wires=0)


def p0(state: str, basis: str) -> float:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        _ops(state, basis)
        return qml.probs(wires=0)

    return float(circuit()[0])


def measure(state: str, basis: str, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(state, basis)
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


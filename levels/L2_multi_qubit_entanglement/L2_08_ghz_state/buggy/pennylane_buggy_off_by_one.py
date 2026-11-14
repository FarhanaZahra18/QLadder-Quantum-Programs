"""BUGGY VARIANT of L2-08 (PennyLane).

Bug: off-by-one in the CNOT loop: range(n - 2) instead of range(n - 1).
The last qubit is never linked, so it stays |0>. For n = 3 you get 000 and 110, not 000 and 111.
"""
import numpy as np
import pennylane as qml


def _ops(n: int) -> None:
    qml.Hadamard(wires=0)
    for i in range(n - 2):   # BUG: off-by-one, should be range(n - 1)
        qml.CNOT(wires=[i, i + 1])


def statevector(n: int = 3) -> np.ndarray:
    dev = qml.device("default.qubit", wires=n)

    @qml.qnode(dev)
    def circuit():
        _ops(n)
        return qml.state()

    return np.asarray(circuit())


def sample(n: int = 3, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=n, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(n)
        return qml.counts(wires=range(n))

    return {str(k): int(v) for k, v in circuit().items()}


"""BUGGY VARIANT of L2-06 (PennyLane).

Bug: H is applied to the TARGET (qubit 1) instead of the control (qubit 0).
The control stays |0>, so the CNOT never fires: result is |0>|+>, NOT entangled.
Counts show 00 and 01 (qubit 0 first), each ~50%.
"""
import numpy as np
import pennylane as qml


def _ops() -> None:
    qml.Hadamard(wires=1)  # BUG: H should be on the control, wire 0
    qml.CNOT(wires=[0, 1])


def statevector() -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _ops()
        return qml.state()

    return np.asarray(circuit())


def sample(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=2, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops()
        return qml.counts(wires=[0, 1])

    return {str(k): int(v) for k, v in circuit().items()}


def concurrence(sv: np.ndarray) -> float:
    """2|ad - bc| for a|00>+b|01>+c|10>+d|11>.  0 = product state, 1 = maximally entangled."""
    a, b, c, d = sv
    return float(2 * abs(a * d - b * c))


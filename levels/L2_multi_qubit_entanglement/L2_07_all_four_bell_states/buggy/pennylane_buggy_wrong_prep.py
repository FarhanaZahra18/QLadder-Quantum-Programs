"""BUGGY VARIANT of L2-07 (PennyLane).

Bug: wrong preparation flags for Phi-: (0, 1) instead of (1, 0), i.e. X on the wrong qubit.
"phi_minus" actually produces Psi+: the qubits disagree instead of agreeing, and the sign is +.
"""
import numpy as np
import pennylane as qml

PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (0, 1), "psi_minus": (1, 1)}  # BUG: phi_minus needs (1, 0)


def _ops(name: str, basis: str = "Z") -> None:
    x, y = PREP[name]
    if x:
        qml.PauliX(wires=0)
    if y:
        qml.PauliX(wires=1)
    qml.Hadamard(wires=0)
    qml.CNOT(wires=[0, 1])
    if basis == "X":
        qml.Hadamard(wires=0)
        qml.Hadamard(wires=1)


def statevector(name: str) -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _ops(name)
        return qml.state()

    return np.asarray(circuit())


def sample(name: str, basis: str = "Z", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=2, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(name, basis)
        return qml.counts(wires=[0, 1])

    return {str(k): int(v) for k, v in circuit().items()}


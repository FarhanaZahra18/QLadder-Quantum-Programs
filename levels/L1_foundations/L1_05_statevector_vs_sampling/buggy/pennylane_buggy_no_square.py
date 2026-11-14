"""BUGGY VARIANT of L1-05 (PennyLane).

Bug: uses the amplitudes directly as probabilities (forgot to square).
For |-> this gives [0.707, -0.707]: a "negative probability" that doesn't sum to 1.
"""
import numpy as np
import pennylane as qml


def prepare(state: str) -> None:
    qml.Hadamard(wires=0)      # |0> -> |+>
    if state == "minus":
        qml.PauliZ(wires=0)    # |+> -> |->


def statevector(state: str = "plus") -> np.ndarray:
    dev = qml.device("default.qubit", wires=1)  # no shots = exact simulation

    @qml.qnode(dev)
    def circuit():
        prepare(state)
        return qml.state()

    return np.asarray(circuit())


def probabilities(state: str = "plus") -> np.ndarray:
    return np.real(statevector(state))  # BUG: should be np.abs(...) ** 2


def sample(state: str = "plus", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        prepare(state)
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


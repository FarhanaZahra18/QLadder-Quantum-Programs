"""L1-05 Statevector vs sampling (PennyLane).

Two ways to look at a quantum state:
  1. Statevector: the exact amplitudes (only possible in a simulator).
  2. Sampling: measure many times and count (what real hardware gives you).
|+> and |-> have DIFFERENT statevectors but give the SAME counts.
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
    return np.abs(statevector(state)) ** 2  # Born rule: probability = |amplitude|^2


def sample(state: str = "plus", shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        prepare(state)
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    for s in ("plus", "minus"):
        print(f"|{s}>  amplitudes: {statevector(s)}  probabilities: {probabilities(s)}  counts: {sample(s)}")

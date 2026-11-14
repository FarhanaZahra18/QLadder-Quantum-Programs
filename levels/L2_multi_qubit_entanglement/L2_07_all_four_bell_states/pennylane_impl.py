"""L2-07 All four Bell states (PennyLane).

|x y> -> H(0) -> CNOT(0,1):  00 Phi+, 01 Psi+, 10 Phi-, 11 Psi-.
"""
import numpy as np
import pennylane as qml

PREP = {"phi_plus": (0, 0), "psi_plus": (0, 1), "phi_minus": (1, 0), "psi_minus": (1, 1)}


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for n in PREP:
        print(f"{n:<10} sv={statevector(n)}  Z counts={sample(n)}  X counts={sample(n, 'X')}")

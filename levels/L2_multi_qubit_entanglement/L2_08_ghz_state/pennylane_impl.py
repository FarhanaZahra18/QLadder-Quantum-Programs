"""L2-08 GHZ state (PennyLane).

H on wire 0, then CNOT chain 0->1->...->(n-1)  ->  (|0...0> + |1...1>)/sqrt(2).
"""
import numpy as np
import pennylane as qml


def _ops(n: int) -> None:
    qml.Hadamard(wires=0)
    for i in range(n - 1):   # n-1 CNOTs link all n qubits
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


if __name__ == "__main__":
    for n in (3, 5):
        print(f"GHZ-{n} counts:", sample(n), "  <- only all-0 or all-1")

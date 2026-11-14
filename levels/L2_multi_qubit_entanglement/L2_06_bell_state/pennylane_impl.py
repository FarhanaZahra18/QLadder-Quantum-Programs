"""L2-06 Bell state |Phi+> (PennyLane).

H, then CNOT  ->  (|00> + |11>)/sqrt(2). Each qubit is random, but they always agree.
"""
import numpy as np
import pennylane as qml


def _ops() -> None:
    qml.Hadamard(wires=0)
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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    sv = statevector()
    print("Statevector (|00>,|01>,|10>,|11>):", sv)
    print("Counts:", sample(), "  <- only 00 and 11: the qubits always agree")
    print("Concurrence:", round(concurrence(sv), 3), "  (1 = maximally entangled)")

"""L4-05 Grover search, 2 qubits (PennyLane). Same oracle and diffusion as qiskit_impl.py.
(PennyLane also has qml.GroverOperator for the diffusion; it is built by hand here to match.)
"""
import numpy as np
import pennylane as qml

dev = qml.device("default.qubit", wires=2)


def oracle(w: str):
    zeros = [i for i, b in enumerate(w) if b == "0"]
    for i in zeros:
        qml.PauliX(wires=i)
    qml.CZ(wires=[0, 1])
    for i in zeros:
        qml.PauliX(wires=i)


def diffusion():
    for i in (0, 1):
        qml.Hadamard(wires=i)
    for i in (0, 1):
        qml.PauliX(wires=i)
    qml.CZ(wires=[0, 1])
    for i in (0, 1):
        qml.PauliX(wires=i)
    for i in (0, 1):
        qml.Hadamard(wires=i)


@qml.qnode(dev)
def _probs(w, iterations):
    for i in (0, 1):
        qml.Hadamard(wires=i)
    for _ in range(iterations):
        oracle(w)
        diffusion()
    return qml.probs(wires=[0, 1])


def probabilities(w: str, iterations: int = 1) -> np.ndarray:
    return np.asarray(_probs(w, iterations))


def p_success(w: str, iterations: int = 1) -> float:
    return float(probabilities(w, iterations)[int(w, 2)])


def most_likely(w: str, iterations: int = 1) -> str:
    return format(int(np.argmax(probabilities(w, iterations))), "02b")


def counts(w: str, shots: int = 1000, seed: int = 42) -> dict[str, int]:
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=2, seed=seed))
    def circuit():
        for i in (0, 1):
            qml.Hadamard(wires=i)
        oracle(w)
        diffusion()
        return qml.counts(wires=[0, 1])
    return {str(k): int(v) for k, v in circuit().items()}


if __name__ == "__main__":
    print("marked | P(success) after 0, 1, 2, 3 iterations | 1000 shots, 1 iteration")
    for w in ("00", "01", "10", "11"):
        ps = [round(p_success(w, k), 3) for k in range(4)]
        print(f"  {w}   | {ps}                  | {counts(w)}")

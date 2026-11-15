"""L4-05 BUGGY (pennylane): diffusion_missing_h.

The diffusion forgets its H layers, so nothing is amplified: every outcome stays at 25%.
Weak checks pass: "P(marked) >= 1/4" (as good as chance), and "marked is the most likely"
for w = 00, because argmax breaks the four-way tie by picking index 0.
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
        qml.PauliX(wires=i)  # BUG: H layers missing; reflects about |00>, not about the mean
    qml.CZ(wires=[0, 1])
    for i in (0, 1):
        qml.PauliX(wires=i)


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

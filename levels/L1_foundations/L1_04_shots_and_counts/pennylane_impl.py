"""L1-04 Shots and counts (PennyLane).

Each run ("shot") of a superposition gives 0 or 1 at random. We estimate
P(1) = count of "1" / shots. More shots -> the estimate gets closer to the true 0.5.
"""
import pennylane as qml


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)  # equal superposition, true P(1) = 0.5
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


def estimate_p1(shots: int, seed: int | None = 42) -> float:
    counts = run(shots=shots, seed=seed)
    return counts.get("1", 0) / shots  # divide by the shots we actually used


if __name__ == "__main__":
    for shots in (10, 100, 1000, 10_000):
        p1 = estimate_p1(shots)
        print(f"{shots:>6} shots: P(1) ~ {p1:.4f}   error = {abs(p1 - 0.5):.4f}")

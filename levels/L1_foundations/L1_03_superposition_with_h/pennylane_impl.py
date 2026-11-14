"""L1-03 Superposition with H (PennyLane).

H turns |0> into (|0> + |1>)/sqrt(2): an equal superposition.
Measuring gives 0 about half the time and 1 about half the time.
"""
import pennylane as qml


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)  # |0> -> (|0> + |1>)/sqrt(2)
        return qml.counts(wires=0)

    return {str(k): int(v) for k, v in circuit().items()}


if __name__ == "__main__":
    print("Counts (seed 42):", run())
    print("Counts (no seed, changes every run):", run(seed=None))

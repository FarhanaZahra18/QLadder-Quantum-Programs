"""BUGGY VARIANT of L1-04 (PennyLane).

Bug: divides by a hard-coded 1000 instead of the real number of shots.
Correct only when shots == 1000; with 10 shots P(1) looks like ~0.005, with 10,000 it exceeds 1.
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
    return counts.get("1", 0) / 1000  # BUG: should divide by shots


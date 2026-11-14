"""L1-04 Shots and counts (Qiskit).

Each run ("shot") of a superposition gives 0 or 1 at random. We estimate
P(1) = count of "1" / shots. More shots -> the estimate gets closer to the true 0.5.
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.h(0)  # equal superposition, true P(1) = 0.5
    qc.measure_all()
    return qc


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    result = StatevectorSampler(seed=seed).run([build_circuit()], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


def estimate_p1(shots: int, seed: int | None = 42) -> float:
    counts = run(shots=shots, seed=seed)
    return counts.get("1", 0) / shots  # divide by the shots we actually used


if __name__ == "__main__":
    for shots in (10, 100, 1000, 10_000):
        p1 = estimate_p1(shots)
        print(f"{shots:>6} shots: P(1) ~ {p1:.4f}   error = {abs(p1 - 0.5):.4f}")

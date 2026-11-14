"""L1-04 Shots and counts (Cirq).

Each run ("repetition" in Cirq) of a superposition gives 0 or 1 at random. We estimate
P(1) = count of "1" / repetitions. More repetitions -> closer to the true 0.5.
"""
import cirq


def build_circuit() -> cirq.Circuit:
    q = cirq.LineQubit(0)
    return cirq.Circuit(cirq.H(q), cirq.measure(q, key="m"))  # true P(1) = 0.5


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(), repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}


def estimate_p1(shots: int, seed: int | None = 42) -> float:
    counts = run(shots=shots, seed=seed)
    return counts.get("1", 0) / shots  # divide by the shots we actually used


if __name__ == "__main__":
    for shots in (10, 100, 1000, 10_000):
        p1 = estimate_p1(shots)
        print(f"{shots:>6} shots: P(1) ~ {p1:.4f}   error = {abs(p1 - 0.5):.4f}")

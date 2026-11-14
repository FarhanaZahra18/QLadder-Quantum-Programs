"""BUGGY VARIANT of L1-04 (Cirq).

Bug: divides by a hard-coded 1000 instead of the real number of shots.
Correct only when shots == 1000; with 10 shots P(1) looks like ~0.005, with 10,000 it exceeds 1.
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
    return counts.get("1", 0) / 1000  # BUG: should divide by shots


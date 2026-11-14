"""BUGGY VARIANT of L1-01 (Cirq).

Bug: a stray X gate left in from debugging flips the qubit to |1>.
Expected: always "0". Actual: always "1".
"""
import cirq


def build_circuit() -> cirq.Circuit:
    q = cirq.LineQubit(0)
    return cirq.Circuit(cirq.X(q), cirq.measure(q, key="m"))  # BUG: stray X


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(), repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}

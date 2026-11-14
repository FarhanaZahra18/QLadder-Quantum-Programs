"""BUGGY VARIANT of L1-02 (Cirq).

Bug: X applied twice (copy-paste). X·X = I, so the flip cancels out.
Expected: always "1". Actual: always "0".
"""
import cirq


def build_circuit() -> cirq.Circuit:
    q = cirq.LineQubit(0)
    return cirq.Circuit(cirq.X(q), cirq.X(q), cirq.measure(q, key="m"))  # BUG: second X


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(), repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}

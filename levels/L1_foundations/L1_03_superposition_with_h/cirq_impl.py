"""L1-03 Superposition with H (Cirq).

H turns |0> into (|0> + |1>)/sqrt(2): an equal superposition.
Measuring gives 0 about half the time and 1 about half the time.
"""
import cirq


def build_circuit() -> cirq.Circuit:
    q = cirq.LineQubit(0)
    return cirq.Circuit(
        cirq.H(q),                  # |0> -> (|0> + |1>)/sqrt(2)
        cirq.measure(q, key="m"),
    )


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(), repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}


if __name__ == "__main__":
    print(build_circuit())
    print("Counts (seed 42):", run())
    print("Counts (no seed, changes every run):", run(seed=None))

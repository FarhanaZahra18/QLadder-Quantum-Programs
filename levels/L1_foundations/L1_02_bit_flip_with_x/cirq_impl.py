"""L1-02 Bit flip with X (Cirq).

The X gate is the quantum NOT: it flips |0> to |1>. Measuring gives 1 every time.
"""
import cirq


def build_circuit() -> cirq.Circuit:
    q = cirq.LineQubit(0)
    return cirq.Circuit(
        cirq.X(q),                  # X gate: |0> -> |1>
        cirq.measure(q, key="m"),
    )


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(), repetitions=shots).histogram(key="m")
    return {format(k, "b"): v for k, v in hist.items()}


if __name__ == "__main__":
    print(build_circuit())
    print("Counts:", run())

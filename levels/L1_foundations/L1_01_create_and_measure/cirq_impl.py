"""L1-01 Create and measure one qubit (Cirq).

A new qubit always starts in |0>. Measuring it gives 0 every time.
"""
import cirq


def build_circuit() -> cirq.Circuit:
    q = cirq.LineQubit(0)                       # one qubit, starts in |0>
    return cirq.Circuit(cirq.measure(q, key="m"))  # measure it, store result under key "m"


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    result = cirq.Simulator(seed=seed).run(build_circuit(), repetitions=shots)
    hist = result.histogram(key="m")            # e.g. Counter({0: 1000})
    return {format(k, "b"): v for k, v in hist.items()}  # same format as Qiskit: {"0": 1000}


if __name__ == "__main__":
    print(build_circuit())
    print("Counts:", run())

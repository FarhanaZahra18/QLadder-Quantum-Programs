"""L1-13 Quantum random number generator (Cirq).

H on every qubit, measure once per repetition -> random bits. Rejection sampling for a fair range.
result.measurements["m"] holds one row of bits per repetition.
"""
from math import ceil, log2

import cirq


def build_circuit(n_qubits: int = 3) -> cirq.Circuit:
    qs = cirq.LineQubit.range(n_qubits)
    return cirq.Circuit(cirq.H.on_each(*qs), cirq.measure(*qs, key="m"))


def sample_bitstrings(n_qubits: int, shots: int, seed: int | None = None) -> list[str]:
    rows = cirq.Simulator(seed=seed).run(build_circuit(n_qubits), repetitions=shots).measurements["m"]
    return ["".join(str(int(b)) for b in row) for row in rows]


def random_ints(count: int, low: int, high: int, seed: int | None = None) -> list[int]:
    """`count` fair random integers in [low, high] (both included)."""
    size = high - low + 1
    n = max(1, ceil(log2(size)))
    out: list[int] = []
    while len(out) < count:
        for b in sample_bitstrings(n, shots=2 * (count - len(out)), seed=seed):
            value = int(b, 2)
            if value < size:          # keep only values that fit evenly, reject the rest
                out.append(low + value)
            if len(out) == count:
                break
        seed = None if seed is None else seed + 1
    return out


if __name__ == "__main__":
    print(build_circuit(3))
    print("Random bits (8 shots of 3 qubits):", sample_bitstrings(3, shots=8, seed=7))
    print("Ten dice rolls:", random_ints(10, 1, 6, seed=7))
    print("No seed, changes every run:", random_ints(10, 1, 6))

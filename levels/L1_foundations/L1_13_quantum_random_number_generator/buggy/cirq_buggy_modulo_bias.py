"""BUGGY VARIANT of L1-13 (Cirq).

Bug: MODULO BIAS. Maps 3 random bits (0-7) onto a dice with `value % 6`.
0 and 1 come up twice as often (0,6 -> 0 and 1,7 -> 1), so 1 and 2 are rolled 2/8 of the time, not 1/6.
Every single roll looks fine; only the distribution is wrong.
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
    size = high - low + 1
    n = max(1, ceil(log2(size)))
    bits = sample_bitstrings(n, shots=count, seed=seed)
    return [low + int(b, 2) % size for b in bits]  # BUG: modulo bias, should reject values >= size

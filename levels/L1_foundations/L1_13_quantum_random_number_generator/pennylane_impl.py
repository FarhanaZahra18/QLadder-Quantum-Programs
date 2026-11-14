"""L1-13 Quantum random number generator (PennyLane).

H on every qubit, measure once per shot -> random bits. Rejection sampling for a fair range.
qml.sample() returns one row of bits per shot.
"""
from math import ceil, log2

import pennylane as qml


def sample_bitstrings(n_qubits: int, shots: int, seed: int | None = None) -> list[str]:
    dev = qml.device("default.qubit", wires=n_qubits, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        for w in range(n_qubits):
            qml.Hadamard(wires=w)
        return qml.sample(wires=range(n_qubits))

    rows = circuit().reshape(shots, n_qubits)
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
    print("Random bits (8 shots of 3 qubits):", sample_bitstrings(3, shots=8, seed=7))
    print("Ten dice rolls:", random_ints(10, 1, 6, seed=7))
    print("No seed, changes every run:", random_ints(10, 1, 6))

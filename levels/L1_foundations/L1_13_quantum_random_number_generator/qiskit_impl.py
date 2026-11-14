"""L1-13 Quantum random number generator (Qiskit).

Put n qubits in superposition with H and measure: each shot gives n truly random bits.
To get a fair number in a range that isn't a power of 2 (e.g. a dice roll 1-6),
we use REJECTION SAMPLING: draw 3 bits (0-7) and throw away 6 and 7.
(On a simulator the randomness comes from a classical generator; on real hardware it's quantum.)
"""
from math import ceil, log2

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit(n_qubits: int = 3) -> QuantumCircuit:
    qc = QuantumCircuit(n_qubits)
    qc.h(range(n_qubits))  # every qubit 50/50
    qc.measure_all()
    return qc


def sample_bitstrings(n_qubits: int, shots: int, seed: int | None = None) -> list[str]:
    result = StatevectorSampler(seed=seed).run([build_circuit(n_qubits)], shots=shots).result()
    return result[0].data.meas.get_bitstrings()  # one bitstring per shot, in order


def random_ints(count: int, low: int, high: int, seed: int | None = None) -> list[int]:
    """`count` fair random integers in [low, high] (both included)."""
    size = high - low + 1
    n = max(1, ceil(log2(size)))  # bits needed
    out: list[int] = []
    while len(out) < count:
        for b in sample_bitstrings(n, shots=2 * (count - len(out)), seed=seed):
            value = int(b, 2)
            if value < size:          # keep only values that fit evenly...
                out.append(low + value)
            # ...and reject the rest (e.g. 6 and 7 for a dice)
            if len(out) == count:
                break
        seed = None if seed is None else seed + 1  # new seed if we need another round
    return out


if __name__ == "__main__":
    print(build_circuit(3).draw())
    print("Random bits (8 shots of 3 qubits):", sample_bitstrings(3, shots=8, seed=7))
    print("Ten dice rolls:", random_ints(10, 1, 6, seed=7))
    print("No seed, changes every run:", random_ints(10, 1, 6))

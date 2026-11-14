"""L1-03 Superposition with H (Qiskit).

H turns |0> into (|0> + |1>)/sqrt(2): an equal superposition.
Measuring gives 0 about half the time and 1 about half the time.
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)  # starts in |0>
    qc.h(0)                 # Hadamard: |0> -> (|0> + |1>)/sqrt(2)
    qc.measure_all()
    return qc


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    result = StatevectorSampler(seed=seed).run([build_circuit()], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


if __name__ == "__main__":
    print(build_circuit().draw())
    print("Counts (seed 42):", run())
    print("Counts (no seed, changes every run):", run(seed=None))

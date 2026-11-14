"""L1-02 Bit flip with X (Qiskit).

The X gate is the quantum NOT: it flips |0> to |1>. Measuring gives 1 every time.
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)  # one qubit, starts in |0>
    qc.x(0)                 # X gate: |0> -> |1>
    qc.measure_all()
    return qc


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    result = StatevectorSampler(seed=seed).run([build_circuit()], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


if __name__ == "__main__":
    print(build_circuit().draw())
    print("Counts:", run())

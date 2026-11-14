"""BUGGY VARIANT of L1-02 (Qiskit).

Bug: X applied twice (copy-paste). X·X = I, so the flip cancels out.
Expected: always "1". Actual: always "0".
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.x(0)
    qc.x(0)  # BUG: duplicated line undoes the first X
    qc.measure_all()
    return qc


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    result = StatevectorSampler(seed=seed).run([build_circuit()], shots=shots).result()
    return dict(result[0].data.meas.get_counts())

"""BUGGY VARIANT of L1-01 (Qiskit).

Bug: a stray X gate left in from debugging flips the qubit to |1>.
Expected: always "0". Actual: always "1".
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.x(0)  # BUG: should not be here
    qc.measure_all()
    return qc


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    result = StatevectorSampler(seed=seed).run([build_circuit()], shots=shots).result()
    return dict(result[0].data.meas.get_counts())

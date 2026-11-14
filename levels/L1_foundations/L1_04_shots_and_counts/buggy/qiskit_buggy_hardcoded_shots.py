"""BUGGY VARIANT of L1-04 (Qiskit).

Bug: divides by a hard-coded 1000 instead of the real number of shots.
Correct only when shots == 1000; with 10 shots P(1) looks like ~0.005, with 10,000 it exceeds 1.
"""
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.h(0)  # equal superposition, true P(1) = 0.5
    qc.measure_all()
    return qc


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    result = StatevectorSampler(seed=seed).run([build_circuit()], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


def estimate_p1(shots: int, seed: int | None = 42) -> float:
    counts = run(shots=shots, seed=seed)
    return counts.get("1", 0) / 1000  # BUG: should divide by shots


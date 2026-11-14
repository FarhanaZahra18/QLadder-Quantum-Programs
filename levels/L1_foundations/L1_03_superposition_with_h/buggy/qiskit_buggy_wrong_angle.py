"""BUGGY VARIANT of L1-03 (Qiskit).

Bug: RY(pi/4) used instead of H, thinking it makes an equal superposition.
It doesn't: P(1) = sin^2(pi/8) ~ 0.15, so results are ~85% "0", ~15% "1".
"""
from math import pi

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.ry(pi / 4, 0)  # BUG: equal superposition needs RY(pi/2), or just H
    qc.measure_all()
    return qc


def run(shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    result = StatevectorSampler(seed=seed).run([build_circuit()], shots=shots).result()
    return dict(result[0].data.meas.get_counts())

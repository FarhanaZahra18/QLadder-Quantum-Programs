"""BUGGY VARIANT of L1-09 (Qiskit).

Bug: the second H is missing, so the two paths never recombine.
Result is always 50/50, whatever the phase: no interference.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def build_circuit(phi: float = 0.0) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.h(0)         # split
    qc.p(phi, 0)    # phase on the |1> path
    # BUG: second H missing, paths never recombine
    return qc


def p1(phi: float) -> float:
    return float(np.abs(Statevector.from_instruction(build_circuit(phi)).data[1]) ** 2)


def sample(phi: float, shots: int = 1000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit(phi)
    qc.measure_all()
    result = StatevectorSampler(seed=seed).run([qc], shots=shots).result()
    return dict(result[0].data.meas.get_counts())


"""L8-05 BUGGY (qiskit): majority_vote_off_by_one.

The decoder returns 1 when at least d//2 qubits read 1, instead of more than d//2. For |1_L> this is
even more forgiving, so its logical error looks better than the formula; for |0_L> a single flip at d = 3
already decodes as 1.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l8_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def decode(bits) -> int:
    return int(sum(bits) > len(bits) // 2 - 1)                   # BUG: off by one, ties of d//2 ones go to 1


def encode(d: int, logical: int) -> QuantumCircuit:
    qc = QuantumCircuit(d)
    if logical:
        qc.x(0)
    for q in range(1, d):
        qc.cx(0, q)
    return qc


def build_circuit() -> QuantumCircuit:
    return encode(5, 1)


def noisy_distribution(d: int, p: float, logical: int) -> np.ndarray:
    flip = Kraus([np.sqrt(1 - p) * np.eye(2), np.sqrt(p) * np.array([[0, 1], [1, 0]])])
    rho = DensityMatrix(encode(d, logical))
    for q in range(d):
        rho = rho.evolve(flip, [q])
    return rho.reverse_qargs().probabilities()                    # q0-first


def logical_error(d: int, p: float, logical: int = 0) -> float:
    return common.logical_error_from_distribution(noisy_distribution(d, p, logical), d, logical, decode)

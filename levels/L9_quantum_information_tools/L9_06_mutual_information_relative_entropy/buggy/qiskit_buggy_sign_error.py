"""L9-06 BUGGY (qiskit): sign_error.

Mutual information is computed as S(A) + S(B) + S(AB) instead of S(A) + S(B) - S(AB). For pure global states
S(AB) = 0, so the result is still right; for every mixed state it is too large by 2 S(AB).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, mutual_information as qiskit_mi, partial_trace

_spec = importlib.util.spec_from_file_location("l9_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
NOISE = {"depol": lambda p: [np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)],
         "phase_flip": lambda p: [np.sqrt(1 - p) * I2, np.sqrt(p) * Z]}


def build_circuit(name="noisy_bell") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.STATES[name]:
        if op[0] not in NOISE:
            getattr(qc, op[0])(*op[1:])
    return qc


def _dm(name) -> DensityMatrix:
    rho = DensityMatrix.from_label("00")
    for op in common.STATES[name]:
        if op[0] in NOISE:
            rho = rho.evolve(Kraus(NOISE[op[0]](op[1])), [op[2]])
        else:
            qc = QuantumCircuit(2)
            getattr(qc, op[0])(*op[1:])
            rho = rho.evolve(qc)
    return rho


def density_matrix(name) -> np.ndarray:
    return _dm(name).reverse_qargs().data                          # q0-first


def reduced(name, keep: int) -> np.ndarray:
    return partial_trace(_dm(name), [1 - keep]).data


def mutual_information(name) -> float:
    return common.entropy(reduced(name, 0)) + common.entropy(reduced(name, 1)) + common.entropy(density_matrix(name))  # BUG: + S(AB)


def library_mi(name) -> float:
    return float(qiskit_mi(_dm(name)))


def mi_as_relative_entropy(name) -> float:
    return common.relative_entropy(density_matrix(name), np.kron(reduced(name, 0), reduced(name, 1)))

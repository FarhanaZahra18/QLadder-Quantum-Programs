"""L9-01 BUGGY (qiskit): fidelity_without_sqrt.

The fidelity drops the inner square root (and the square), so it returns Tr(sqrt(rho) sigma sqrt(rho)) =
Tr(rho sigma). That equals the true fidelity whenever one of the two states is pure, so pure-state tests pass.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, state_fidelity

_spec = importlib.util.spec_from_file_location("l9_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])


def depol(p):
    return Kraus([np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)])


def build_circuit(name="noisy_bell") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.STATES[name]:
        if op[0] == "ry":
            qc.ry(op[1], op[2])
        elif op[0] == "h":
            qc.h(op[1])
        elif op[0] == "cx":
            qc.cx(op[1], op[2])
    return qc


def density_matrix(name: str) -> np.ndarray:
    rho = DensityMatrix.from_label("00")
    for op in common.STATES[name]:
        if op[0] == "depol":
            rho = rho.evolve(depol(op[1]), [op[2]])
        else:
            qc = QuantumCircuit(2)
            getattr(qc, op[0])(*op[1:])
            rho = rho.evolve(qc)
    return rho.reverse_qargs().data                                # q0-first


def fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    s = common.psd_sqrt(rho)
    return float(np.real(np.trace(s @ sigma @ s)))                 # BUG: no inner sqrt, no square = Tr(rho sigma)


def library_fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    return float(state_fidelity(DensityMatrix(rho), DensityMatrix(sigma), validate=False))


def compare(a: str, b: str):
    rho, sigma = density_matrix(a), density_matrix(b)
    return fidelity(rho, sigma), common.trace_distance(rho, sigma)

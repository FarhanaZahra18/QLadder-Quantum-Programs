"""L9-07 BUGGY (qiskit): full_transpose.

The "partial" transpose swaps the indices of both qubits, which is the full transpose. It has the same
eigenvalues as rho, so it is never negative: every state looks PPT and every negativity is 0.
The witness does not use the transpose and still works.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, SparsePauliOp

_spec = importlib.util.spec_from_file_location("l9_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])


def depol(p):
    return Kraus([np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)])


def build_circuit(name="werner_0.2") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.STATES[name]:
        if op[0] != "depol":
            getattr(qc, op[0])(*op[1:])
    return qc


def _dm(name) -> DensityMatrix:
    rho = DensityMatrix.from_label("00")
    for op in common.STATES[name]:
        if op[0] == "depol":
            rho = rho.evolve(depol(op[1]), [op[2]])
        else:
            qc = QuantumCircuit(2)
            getattr(qc, op[0])(*op[1:])
            rho = rho.evolve(qc)
    return rho


def density_matrix(name) -> np.ndarray:
    return _dm(name).reverse_qargs().data                          # q0-first: index (a, b)


def partial_transpose(rho: np.ndarray) -> np.ndarray:
    """Transpose qubit B only: rho[a b, a' b'] -> rho[a b', a' b]."""
    return rho.reshape(2, 2, 2, 2).transpose(2, 3, 0, 1).reshape(4, 4)   # BUG: transposes both qubits


def negativity(name) -> float:
    return common.negativity_from_eigenvalues(np.linalg.eigvalsh(partial_transpose(density_matrix(name))))


def is_ppt(name) -> bool:
    return bool(np.linalg.eigvalsh(partial_transpose(density_matrix(name))).min() > -1e-12)


def witness(name) -> float:
    rho = _dm(name)
    xx, yy, zz = (float(rho.expectation_value(SparsePauliOp(l)).real) for l in ("XX", "YY", "ZZ"))
    return common.witness_from_correlators(xx, yy, zz)

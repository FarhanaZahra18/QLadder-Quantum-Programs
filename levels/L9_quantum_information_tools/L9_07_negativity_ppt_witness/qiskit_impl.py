"""L9-07 Negativity, PPT test and entanglement witness (Qiskit).

DensityMatrix simulation with depolarising Kraus noise; partial transpose by reshaping; witness from the
XX, YY, ZZ expectation values.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, SparsePauliOp

_spec = importlib.util.spec_from_file_location("l9_07_common", Path(__file__).parent / "common.py")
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
    return rho.reshape(2, 2, 2, 2).transpose(0, 3, 2, 1).reshape(4, 4)


def negativity(name) -> float:
    return common.negativity_from_eigenvalues(np.linalg.eigvalsh(partial_transpose(density_matrix(name))))


def is_ppt(name) -> bool:
    return bool(np.linalg.eigvalsh(partial_transpose(density_matrix(name))).min() > -1e-12)


def witness(name) -> float:
    rho = _dm(name)
    xx, yy, zz = (float(rho.expectation_value(SparsePauliOp(l)).real) for l in ("XX", "YY", "ZZ"))
    return common.witness_from_correlators(xx, yy, zz)


if __name__ == "__main__":
    print(f"{'state':<14} {'PPT':>5} {'negativity':>11} {'log2 neg':>9} {'<W>':>8}  witness says")
    for name in common.STATES:
        n, w = negativity(name), round(witness(name), 6) + 0.0                  # + 0.0 avoids "-0.0000"
        print(f"{name:<14} {str(is_ppt(name)):>5} {n:11.4f} {np.log2(2 * n + 1):9.4f} {w:+8.4f}  "
              f"{'entangled' if w < -1e-12 else 'no conclusion'}")

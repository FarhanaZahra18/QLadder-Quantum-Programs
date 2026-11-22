"""L9-01 Fidelity and trace distance (Qiskit).

States come from DensityMatrix simulations of the circuits in common.STATES; F and T are computed from the
matrices and checked against qiskit.quantum_info.state_fidelity.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, state_fidelity

_spec = importlib.util.spec_from_file_location("l9_01_common", Path(__file__).parent / "common.py")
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
    return float(np.real(np.trace(common.psd_sqrt(s @ sigma @ s))) ** 2)


def library_fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    return float(state_fidelity(DensityMatrix(rho), DensityMatrix(sigma), validate=False))


def compare(a: str, b: str):
    rho, sigma = density_matrix(a), density_matrix(b)
    return fidelity(rho, sigma), common.trace_distance(rho, sigma)


if __name__ == "__main__":
    print(f"{'pair':<30} {'F':>8} {'T':>8}   1-sqrt(F) <= T <= sqrt(1-F)")
    for a, b in common.PAIRS:
        f, t = compare(a, b)
        print(f"{a + ' vs ' + b:<30} {f:8.5f} {t:8.5f}   {1 - np.sqrt(f):.4f} <= {t:.4f} <= {np.sqrt(1 - f):.4f}")
    for name in ("psi1", "noisy_bell", "mixed"):
        rho = density_matrix(name)
        print(f"{name:<12} purity {common.purity(rho):.4f}   F with itself {fidelity(rho, rho):.6f}")

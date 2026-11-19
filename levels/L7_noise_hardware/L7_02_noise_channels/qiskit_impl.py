"""L7-02 Noise channels (Qiskit).

Write bit-flip, phase-flip and depolarising channels as Kraus operators, apply them with
DensityMatrix.evolve(Kraus(...)), and compare with Qiskit Aer's built-in errors.
Aer's depolarizing_error(lam) means (1 - lam) rho + lam I/2, so our p corresponds to lam = 4p/3.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus
from qiskit_aer.noise import depolarizing_error, pauli_error

_spec = importlib.util.spec_from_file_location("l7_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def kraus(name: str, p: float):
    if name == "bit_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.X]
    if name == "phase_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.Z]
    q = np.sqrt(p / 3)
    return [np.sqrt(1 - p) * common.I2, q * common.X, q * common.Y, q * common.Z]


def apply(name: str, p: float, rho) -> np.ndarray:
    return DensityMatrix(rho).evolve(Kraus(kraus(name, p))).data


def builtin(name: str, p: float, rho) -> np.ndarray:
    if name == "bit_flip":
        err = pauli_error([("X", p), ("I", 1 - p)])
    elif name == "phase_flip":
        err = pauli_error([("Z", p), ("I", 1 - p)])
    else:
        err = depolarizing_error(4 * p / 3, 1)
    return DensityMatrix(rho).evolve(err.to_quantumchannel()).data


def build_circuit():
    qc = QuantumCircuit(1)
    qc.ry(1.1, 0)
    return qc


def error_rate(p: float) -> float:
    """P(read 1) after bit flip on |0>."""
    return float(np.real(apply("bit_flip", p, common.STATES["|0>"])[1, 1]))


if __name__ == "__main__":
    print("channel      | p    | sum K^dag K = I | Tr(rho) | Bloch of 'generic' after | matches Aer built-in")
    for name in common.CHANNELS:
        for p in common.PS[1:]:
            rho = apply(name, p, common.STATES["generic"])
            complete = np.allclose(common.completeness(kraus(name, p)), np.eye(2))
            print(f"{name:12} | {p:.2f} | {str(complete):15} | {np.real(np.trace(rho)):.3f}   | "
                  f"{np.round(common.bloch(rho), 3)!s:24} | {np.allclose(rho, builtin(name, p, common.STATES['generic']))}")
    print("Bloch of 'generic' before:", np.round(common.bloch(common.STATES["generic"]), 3))
    print("error rate (bit flip on |0>, read 1):", {p: round(error_rate(p), 3) for p in common.PS})

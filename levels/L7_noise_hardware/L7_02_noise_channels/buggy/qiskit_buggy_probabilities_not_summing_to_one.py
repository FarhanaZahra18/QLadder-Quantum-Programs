"""L7-02 BUGGY (qiskit): probabilities_not_summing_to_one.

The depolarising channel gives each of X, Y, Z probability p instead of p/3, so the Kraus probabilities
add up to 1 + 2p and Tr(rho) grows to 1 + 2p. The Bloch vector still points the same way, p = 0 is
unaffected, and bit flip and phase flip are correct.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus
from qiskit_aer.noise import depolarizing_error, pauli_error

_spec = importlib.util.spec_from_file_location("l7_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def kraus(name: str, p: float):
    if name == "bit_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.X]
    if name == "phase_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.Z]
    q = np.sqrt(p)                          # BUG: each Pauli gets probability p, not p/3 (total 1 + 2p)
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


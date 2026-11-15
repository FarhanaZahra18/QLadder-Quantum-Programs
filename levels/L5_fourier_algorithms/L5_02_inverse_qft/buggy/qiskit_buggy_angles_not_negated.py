"""L5-02 BUGGY (qiskit): angles_not_negated.

The gates are reversed correctly but the controlled-phase angles keep their + sign.
Phase readout then returns -m mod 8 instead of m, EXCEPT for phi = 0 and phi = 1/2,
where e^(i theta) = +-1 and the sign of the angle cannot matter.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate
from qiskit.quantum_info import Operator, Statevector

_spec = importlib.util.spec_from_file_location("l5_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_QUBITS


def qft(qc: QuantumCircuit, n: int = N):
    for j in range(n):
        qc.h(j)
        for k in range(j + 1, n):
            qc.cp(2 * np.pi / 2 ** (k - j + 1), k, j)
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)


def inverse_qft(qc: QuantumCircuit, n: int = N):
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(2 * np.pi / 2 ** (k - j + 1), k, j)      # BUG: angle not negated
        qc.h(j)


def build_circuit(n: int = N) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    inverse_qft(qc, n)
    return qc


def iqft_matrix(n: int = N) -> np.ndarray:
    return Operator(build_circuit(n)).reverse_qargs().data


def builtin_iqft_matrix(n: int = N) -> np.ndarray:
    qc = QuantumCircuit(n)
    qc.append(QFTGate(n).inverse(), list(range(n))[::-1])   # reversed: QFTGate is little-endian (L5-01)
    return Operator(qc).reverse_qargs().data


def roundtrip_matrix(n: int = N) -> np.ndarray:
    qc = QuantumCircuit(n)
    qft(qc, n)
    inverse_qft(qc, n)
    return Operator(qc).reverse_qargs().data


def readout_probs(phi: float) -> np.ndarray:
    """Prepare the phase state for phi, apply QFT-dagger, return P(m) for m = 0..7."""
    qc = QuantumCircuit(N)
    qc.h(range(N))
    for j, a in enumerate(common.phase_angles(phi)):
        qc.p(a, j)
    qc.barrier()
    inverse_qft(qc)
    return Statevector.from_instruction(qc).reverse_qargs().probabilities()

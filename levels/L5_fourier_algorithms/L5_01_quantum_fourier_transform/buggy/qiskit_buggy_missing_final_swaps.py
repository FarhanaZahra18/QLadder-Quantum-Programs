"""L5-01 BUGGY (qiskit): missing_final_swaps.

The final SWAPs are left out, so the output bits come out in REVERSED order.
For any basis input the probabilities are still uniform (1/8 each), so probability-only
tests and the classic "QFT of |000>" test pass. A periodic input reveals it.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate, StatePreparation
from qiskit.quantum_info import Operator, Statevector

_spec = importlib.util.spec_from_file_location("l5_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_QUBITS


def qft(qc: QuantumCircuit, n: int = N):
    for j in range(n):
        qc.h(j)
        for k in range(j + 1, n):
            qc.cp(2 * np.pi / 2 ** (k - j + 1), k, j)
    for i in range(n // 2):
        pass                                       # BUG: final swaps missing; output bits come out reversed


def build_circuit(n: int = N) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    qft(qc, n)
    return qc


def qft_matrix(n: int = N) -> np.ndarray:
    return Operator(build_circuit(n)).reverse_qargs().data       # qubit-0-first


def builtin_matrix(n: int = N) -> np.ndarray:
    qc = QuantumCircuit(n)
    qc.append(QFTGate(n), list(range(n))[::-1])                   # reversed: QFTGate is little-endian
    return Operator(qc).reverse_qargs().data


def qft_probs(input_state) -> np.ndarray:
    """|QFT psi|^2 for a qubit-0-first input vector."""
    qc = QuantumCircuit(N)
    qc.append(StatePreparation(np.asarray(input_state, dtype=complex)), list(range(N))[::-1])
    qft(qc)
    return Statevector.from_instruction(qc).reverse_qargs().probabilities()

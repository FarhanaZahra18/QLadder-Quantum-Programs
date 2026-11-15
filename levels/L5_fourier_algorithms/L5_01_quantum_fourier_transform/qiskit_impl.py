"""L5-01 Quantum Fourier Transform (Qiskit).

Built by hand on n = 3 qubits (q0 = most significant bit):
  for each qubit j: H(q_j), then controlled-phase(2 pi / 2^(k-j+1)) from every later qubit k
  finally SWAP q_i <-> q_(n-1-i) to put the output bits in the right order.
Checks: equals the DFT matrix; QFT of a periodic state peaks at multiples of N/r (the idea behind Shor).
!! Qiskit's built-in QFTGate is the DFT on Qiskit's LITTLE-ENDIAN numbering: put it on the
   qubits in reverse order to get the textbook (q0-first) QFT.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate, StatePreparation
from qiskit.quantum_info import Operator, Statevector

_spec = importlib.util.spec_from_file_location("l5_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_QUBITS


def qft(qc: QuantumCircuit, n: int = N):
    for j in range(n):
        qc.h(j)
        for k in range(j + 1, n):
            qc.cp(2 * np.pi / 2 ** (k - j + 1), k, j)
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)                      # reverse the output order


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


if __name__ == "__main__":
    print(build_circuit().draw())
    print("hand-built QFT == DFT matrix:", np.allclose(qft_matrix(), common.dft()))
    print("built-in QFTGate (qubits reversed) == DFT:", np.allclose(builtin_matrix(), common.dft()))
    print("QFT|000>: probabilities", np.round(qft_probs(np.eye(8)[0]), 3), "(uniform)")
    print("QFT|101>: amplitudes   ", np.round(qft_matrix()[:, 5], 3))
    for r in (2, 4):
        p = qft_probs(common.periodic_state(r))
        print(f"period r = {r}: peaks at {[k for k in range(8) if p[k] > 1e-9]}  (multiples of N/r = {8 // r})")

"""L5-02 Inverse QFT (Qiskit).

QFT-dagger = the QFT run BACKWARDS: same gates in reverse order, every phase angle NEGATED.
  swaps first, then for j = n-1 .. 0: controlled-phase(-2 pi / 2^(k-j+1)) from later qubits k, then H(q_j)
Main use: PHASE READOUT. A register in (1/sqrt N) sum_x e^{2 pi i phi x}|x> is turned into |phi N>.
If phi = m/N exactly, the answer m comes out with certainty; otherwise the nearest values are most likely.
That is the last step of quantum phase estimation (L5-04).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate
from qiskit.quantum_info import Operator, Statevector

_spec = importlib.util.spec_from_file_location("l5_02_common", Path(__file__).parent / "common.py")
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
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), k, j)     # negated angle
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


if __name__ == "__main__":
    print(build_circuit().draw())
    print("QFT-dagger == DFT-dagger:", np.allclose(iqft_matrix(), common.dft().conj().T))
    print("QFT then QFT-dagger == identity:", np.allclose(roundtrip_matrix(), np.eye(8)))
    print("phase readout, phi = m/8 (exact):")
    for m in range(8):
        p = readout_probs(m / 8)
        print(f"   phi = {m}/8 -> measured {int(np.argmax(p))} with P = {p.max():.3f}")
    p = readout_probs(0.3)
    print("phi = 0.3 (not a multiple of 1/8): P(m) =", np.round(p, 3), "-> peaks near 0.3 x 8 = 2.4")

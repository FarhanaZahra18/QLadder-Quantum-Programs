"""L5-04 Quantum phase estimation (Qiskit).

U|psi> = e^{2 pi i phi}|psi>. Find phi with n = 3 counting qubits (q0 = most significant) + 1 target (q3).
  1. target -> |psi>,  H on every counting qubit
  2. counting qubit j controls U^(2^(n-1-j))   (phase kickback, L3-01/L3-07: qubit j gets phase 2 pi phi 2^(n-1-j))
  3. inverse QFT on the counting register (L5-02)  ->  measure m;  phi ~ m / 8
Exact when phi is a multiple of 1/8; otherwise the nearest values are most likely.
U is a general 2x2 matrix; U^(2^k) is made by repeating controlled-U 2^k times.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
TGT = N


def inverse_qft(qc, n=N):
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), k, j)
        qc.h(j)


def prepare(qc, psi: str):
    if psi in ("1", "-"):
        qc.x(TGT)
    if psi in ("+", "-"):
        qc.h(TGT)


def build_circuit(U=common.T, psi: str = "1") -> QuantumCircuit:
    qc = QuantumCircuit(N + 1)
    prepare(qc, psi)
    qc.h(range(N))
    qc.barrier()
    cu = UnitaryGate(U, label="U").control(1)
    for j in range(N):
        power = 2 ** (N - 1 - j)
        for _ in range(power):
            qc.append(cu, [j, TGT])
    qc.barrier()
    inverse_qft(qc)
    return qc


def estimate_probs(U, psi: str) -> np.ndarray:
    """P(m) for m = 0..7 on the counting register (m read q0-first)."""
    return Statevector.from_instruction(build_circuit(U, psi)).probabilities(list(range(N))[::-1])


def estimate(U, psi: str) -> float:
    return int(np.argmax(estimate_probs(U, psi))) / 2 ** N


if __name__ == "__main__":
    print(build_circuit().draw())
    print("U          | true phi | estimate | P(best) | P over m = 0..7")
    for name, U, psi, phi in common.CASES:
        p = estimate_probs(U, psi)
        print(f"{name:10} | {phi:.4f}   | {estimate(U, psi):.4f}   | {p.max():.3f}   | {np.round(p, 3)}")
    p = estimate_probs(common.T, "+")
    print("T with |+> (NOT an eigenstate):", np.round(p, 3), "-> 0 (from |0>, phi = 0) or 1 (from |1>, phi = 1/8)")

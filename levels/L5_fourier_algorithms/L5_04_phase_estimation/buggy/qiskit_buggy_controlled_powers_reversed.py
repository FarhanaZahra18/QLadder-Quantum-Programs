"""L5-04 BUGGY (qiskit): controlled_powers_reversed.

Counting qubit j applies U^(2^j) instead of U^(2^(n-1-j)): the layout of textbook code
written for Qiskit's little-endian order, used here where q0 is the MOST significant bit.
phi = 0 is still exact, and for phi = 3/8 and 5/8 the right answer is still the MOST LIKELY
outcome (P = 0.73), so "argmax" tests pass. Exact-probability tests catch it.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_04_common", Path(__file__).parent.parent / "common.py")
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
        power = 2 ** j                       # BUG: powers reversed (little-endian textbook layout, but q0 is the MSB here)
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

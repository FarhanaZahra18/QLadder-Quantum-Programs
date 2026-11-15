"""L5-04 BUGGY (cirq): controlled_powers_reversed.

Counting qubit j applies U^(2^j) instead of U^(2^(n-1-j)): the layout of textbook code
written for Qiskit's little-endian order, used here where q0 is the MOST significant bit.
phi = 0 is still exact, and for phi = 3/8 and 5/8 the right answer is still the MOST LIKELY
outcome (P = 0.73), so "argmax" tests pass. Exact-probability tests catch it.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
Q = cirq.LineQubit.range(N + 1)
TGT = Q[N]


def build_circuit(U=common.T, psi: str = "1") -> cirq.Circuit:
    ops = []
    if psi in ("1", "-"):
        ops.append(cirq.X(TGT))
    if psi in ("+", "-"):
        ops.append(cirq.H(TGT))
    ops.append(cirq.H.on_each(*Q[:N]))
    cu = cirq.MatrixGate(np.asarray(U)).controlled()
    for j in range(N):
        power = 2 ** j                       # BUG: powers reversed (little-endian textbook layout, but q0 is the MSB here)
        for _ in range(power):
            ops.append(cu.on(Q[j], TGT))
    ops.append(cirq.qft(*Q[:N], inverse=True))
    return cirq.Circuit(ops)


def estimate_probs(U, psi: str) -> np.ndarray:
    sv = cirq.Simulator(dtype=np.complex128).simulate(build_circuit(U, psi), qubit_order=Q).final_state_vector
    return (np.abs(sv) ** 2).reshape(2 ** N, 2).sum(axis=1)      # sum out the target (last bit)


def estimate(U, psi: str) -> float:
    return int(np.argmax(estimate_probs(U, psi))) / 2 ** N

"""L5-01 BUGGY (cirq): missing_final_swaps.

The final SWAPs are left out, so the output bits come out in REVERSED order.
For any basis input the probabilities are still uniform (1/8 each), so probability-only
tests and the classic "QFT of |000>" test pass. A periodic input reveals it.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_QUBITS
Q = cirq.LineQubit.range(N)


def qft_ops(q=Q):
    n = len(q)
    ops = []
    for j in range(n):
        ops.append(cirq.H(q[j]))
        for k in range(j + 1, n):
            ops.append(cirq.CZPowGate(exponent=2 / 2 ** (k - j + 1))(q[k], q[j]))   # phase 2 pi / 2^m
    for i in range(n // 2):
        pass                                       # BUG: final swaps missing; output bits come out reversed
    return ops


def build_circuit() -> cirq.Circuit:
    return cirq.Circuit(qft_ops())


def qft_matrix() -> np.ndarray:
    return build_circuit().unitary(qubit_order=Q)


def builtin_matrix() -> np.ndarray:
    return cirq.Circuit(cirq.qft(*Q)).unitary(qubit_order=Q)


def qft_probs(input_state) -> np.ndarray:
    sv = cirq.Simulator(dtype=np.complex128).simulate(
        build_circuit(), qubit_order=Q, initial_state=np.asarray(input_state, dtype=np.complex128)).final_state_vector
    return np.abs(sv) ** 2

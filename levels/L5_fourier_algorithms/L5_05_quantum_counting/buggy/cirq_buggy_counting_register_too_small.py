"""L5-05 BUGGY (cirq): counting_register_too_small.

Only 3 counting qubits instead of 5. The phase is then too coarse to count every M:
M = 0, 1, 4, 7, 8 still come out right (the usual test cases), but 2, 3, 5, 6 do not.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T_COUNT = 3                                  # BUG: counting register too small (needs 5 for N = 8)


def outcome_probs(marked, t: int = T_COUNT) -> np.ndarray:
    q = cirq.LineQubit.range(t + common.N_SEARCH)
    count, search = q[:t], q[t:]
    G = common.grover_matrix(list(marked))
    ops = [cirq.H.on_each(*q)]
    for j in range(t):
        Gk = np.linalg.matrix_power(G, 2 ** (t - 1 - j))
        ops.append(cirq.MatrixGate(Gk).controlled().on(count[j], *search))
    ops.append(cirq.qft(*count, inverse=True))
    sv = cirq.Simulator(dtype=np.complex128).simulate(cirq.Circuit(ops), qubit_order=q).final_state_vector
    return (np.abs(sv) ** 2).reshape(2 ** t, 2 ** common.N_SEARCH).sum(axis=1)


def count_marked(marked) -> int:
    m = int(np.argmax(outcome_probs(marked, T_COUNT)))
    return round(common.m_from_outcome(m, T_COUNT))

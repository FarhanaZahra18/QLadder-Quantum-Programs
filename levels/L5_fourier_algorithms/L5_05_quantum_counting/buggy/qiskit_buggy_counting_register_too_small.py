"""L5-05 BUGGY (qiskit): counting_register_too_small.

Only 3 counting qubits instead of 5. The phase is then too coarse to count every M:
M = 0, 1, 4, 7, 8 still come out right (the usual test cases), but 2, 3, 5, 6 do not.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
T_COUNT = 3                                  # BUG: counting register too small (needs 5 for N = 8)


def inverse_qft(qc, q):
    n = len(q)
    for i in range(n // 2):
        qc.swap(q[i], q[n - 1 - i])
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), q[k], q[j])
        qc.h(q[j])


def build_circuit(marked=("101",), t: int = T_COUNT) -> QuantumCircuit:
    count = list(range(t))
    search = list(range(t, t + common.N_SEARCH))
    G = common.grover_matrix(list(marked))
    qc = QuantumCircuit(t + common.N_SEARCH)
    qc.h(count + search)
    for j in count:
        Gk = np.linalg.matrix_power(G, 2 ** (t - 1 - j))
        qc.append(UnitaryGate(Gk, label=f"G^{2 ** (t - 1 - j)}").control(1), [j] + search[::-1])
    inverse_qft(qc, count)
    return qc


def outcome_probs(marked, t: int = T_COUNT) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(marked, t)).probabilities(list(range(t))[::-1])


def count_marked(marked) -> int:
    m = int(np.argmax(outcome_probs(marked, T_COUNT)))
    return round(common.m_from_outcome(m, T_COUNT))

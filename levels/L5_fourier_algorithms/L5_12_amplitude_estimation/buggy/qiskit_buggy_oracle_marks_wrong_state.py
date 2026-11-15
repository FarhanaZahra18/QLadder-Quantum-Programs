"""L5-12 BUGGY (qiskit): oracle_marks_wrong_state.

The oracle S_chi flips the sign of |0> instead of the good state |1>, so Q becomes -Q.
Every eigenphase shifts by pi and the circuit estimates 1 - a instead of a.
At a = 0.5 the two are equal, so a test that only uses a = 0.5 cannot see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import ZGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
T = N
GOOD = "0"                       # BUG: oracle marks |0>, the "bad" state


def inverse_qft(qc, n=N):
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    for j in reversed(range(n)):
        for k in reversed(range(j + 1, n)):
            qc.cp(-2 * np.pi / 2 ** (k - j + 1), k, j)
        qc.h(j)


def controlled_q(qc, c: int, theta: float):
    """controlled-(A S0 A^dag S_chi); rightmost acts first."""
    qc.append(ZGate().control(1, ctrl_state=GOOD, annotated=True), [T, c])   # S_chi: -1 on |good>
    qc.ry(-theta, T)                                                          # A^dag
    qc.cz(c, T)                                                               # S0 = 2|0><0| - I = Z
    qc.ry(theta, T)                                                           # A


def build_circuit(a: float = 0.3) -> QuantumCircuit:
    theta = common.theta_for(a)
    qc = QuantumCircuit(N + 1)
    qc.ry(theta, T)
    qc.h(range(N))
    qc.barrier()
    for j in range(N):
        for _ in range(2 ** (N - 1 - j)):
            controlled_q(qc, j, theta)
    qc.barrier()
    inverse_qft(qc)
    return qc


def m_probs(a: float) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(a)).probabilities(list(range(N))[::-1])


def estimate_distribution(a: float) -> dict:
    return common.estimate_distribution(m_probs(a))


def best_estimate(a: float) -> float:
    d = estimate_distribution(a)
    return max(d, key=d.get)


def p_within_bound(a: float) -> float:
    return sum(p for e, p in estimate_distribution(a).items() if abs(e - a) <= common.error_bound(a) + 1e-12)


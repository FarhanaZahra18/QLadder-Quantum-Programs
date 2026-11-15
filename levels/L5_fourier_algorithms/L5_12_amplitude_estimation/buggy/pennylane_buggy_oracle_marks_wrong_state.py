"""L5-12 BUGGY (pennylane): oracle_marks_wrong_state.

The oracle S_chi flips the sign of |0> instead of the good state |1>, so Q becomes -Q.
Every eigenphase shifts by pi and the circuit estimates 1 - a instead of a.
At a = 0.5 the two are equal, so a test that only uses a = 0.5 cannot see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
T = N
GOOD = "0"                       # BUG: oracle marks |0>, the "bad" state


def controlled_q(c: int, theta: float):
    qml.ctrl(qml.PauliZ(wires=c), control=T, control_values=[int(GOOD)])   # S_chi
    qml.RY(-theta, wires=T)                                                 # A^dag
    qml.CZ(wires=[c, T])                                                    # S0
    qml.RY(theta, wires=T)                                                  # A


@qml.qnode(qml.device("default.qubit", wires=N + 1))
def _qae(a):
    theta = common.theta_for(a)
    qml.RY(theta, wires=T)
    for j in range(N):
        qml.Hadamard(wires=j)
    for j in range(N):
        for _ in range(2 ** (N - 1 - j)):
            controlled_q(j, theta)
    qml.adjoint(qml.QFT)(wires=range(N))
    return qml.probs(wires=range(N))


def m_probs(a: float) -> np.ndarray:
    return np.asarray(_qae(a))


def estimate_distribution(a: float) -> dict:
    return common.estimate_distribution(m_probs(a))


def best_estimate(a: float) -> float:
    d = estimate_distribution(a)
    return max(d, key=d.get)


def p_within_bound(a: float) -> float:
    return sum(p for e, p in estimate_distribution(a).items() if abs(e - a) <= common.error_bound(a) + 1e-12)


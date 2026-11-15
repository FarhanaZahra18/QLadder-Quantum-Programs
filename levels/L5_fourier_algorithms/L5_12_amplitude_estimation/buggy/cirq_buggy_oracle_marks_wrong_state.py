"""L5-12 BUGGY (cirq): oracle_marks_wrong_state.

The oracle S_chi flips the sign of |0> instead of the good state |1>, so Q becomes -Q.
Every eigenphase shifts by pi and the circuit estimates 1 - a instead of a.
At a = 0.5 the two are equal, so a test that only uses a = 0.5 cannot see the bug.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
Q = cirq.LineQubit.range(N + 1)
COUNT, T = Q[:N], Q[N]
GOOD = "0"                       # BUG: oracle marks |0>, the "bad" state
SIM = cirq.Simulator(dtype=np.complex128)


def controlled_q(c, theta: float):
    return [cirq.Z(c).controlled_by(T, control_values=[int(GOOD)]),   # S_chi
            cirq.ry(-theta).on(T),                                     # A^dag
            cirq.CZ(c, T),                                             # S0
            cirq.ry(theta).on(T)]                                      # A


def build_circuit(a: float = 0.3) -> cirq.Circuit:
    theta = common.theta_for(a)
    ops = [cirq.ry(theta).on(T), cirq.H.on_each(*COUNT)]
    for j, c in enumerate(COUNT):
        for _ in range(2 ** (N - 1 - j)):
            ops += controlled_q(c, theta)
    ops.append(cirq.qft(*COUNT, inverse=True))
    return cirq.Circuit(ops)


def m_probs(a: float) -> np.ndarray:
    s = SIM.simulate(build_circuit(a), qubit_order=Q).final_state_vector.reshape(2 ** N, 2)
    return np.sum(np.abs(s) ** 2, axis=1)


def estimate_distribution(a: float) -> dict:
    return common.estimate_distribution(m_probs(a))


def best_estimate(a: float) -> float:
    d = estimate_distribution(a)
    return max(d, key=d.get)


def p_within_bound(a: float) -> float:
    return sum(p for e, p in estimate_distribution(a).items() if abs(e - a) <= common.error_bound(a) + 1e-12)


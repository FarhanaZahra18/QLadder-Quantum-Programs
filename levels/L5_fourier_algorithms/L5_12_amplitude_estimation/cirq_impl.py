"""L5-12 Quantum amplitude estimation (Cirq). Same circuit as qiskit_impl.py.
Oracle: cirq.Z(c).controlled_by(t, control_values=[GOOD]). Inverse QFT: cirq.qft(..., inverse=True).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_COUNT
Q = cirq.LineQubit.range(N + 1)
COUNT, T = Q[:N], Q[N]
GOOD = "1"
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


if __name__ == "__main__":
    print(build_circuit(0.3))
    print("true a  | best a_hat | P(best) | P(|a_hat - a| <= bound) | estimates")
    for a in common.TEST_A:
        d = estimate_distribution(a)
        print(f"{a:.4f}  | {best_estimate(a):.4f}     | {d[best_estimate(a)]:.3f}   | {p_within_bound(a):.3f}"
              f"                   | { {k: round(v, 3) for k, v in sorted(d.items())} }")

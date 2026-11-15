"""L5-09 BUGGY (cirq): eigenvalue_not_inverted.

The ancilla rotation uses sin = lambda / 3 instead of C / lambda, so the kept state is A b (normalised),
not A^-1 b. For this A, A^-1 is Z A Z / det, so |A b| and |A^-1 b| have the same probabilities
whenever b is |0>, |1> or an eigenvector of A. The signs, P(ancilla = 1) or a general b reveal it.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(4)
ANC, CLOCK, X = Q[0], Q[1:3], Q[3]
NC = common.N_CLOCK


def phase_estimation():
    ops = [cirq.H.on_each(*CLOCK)]
    for j, c in enumerate(CLOCK):
        tp = common.T_EVOL * 2 ** (NC - 1 - j)
        ops += [cirq.Z(c) ** (1.5 * tp / np.pi), cirq.rx(-tp).on(X).controlled_by(c)]
    ops.append(cirq.qft(*CLOCK, inverse=True))
    return ops


def eigenvalue_rotation():
    ops = []
    for m in range(1, 2 ** NC):
        theta = 2 * np.arcsin(m / (2 ** NC - 1))          # BUG: rotation grows with lambda, so the circuit computes A b, not A^-1 b
        bits = [int(c) for c in format(m, f"0{NC}b")]
        ops.append(cirq.ry(theta).on(ANC).controlled_by(*CLOCK, control_values=bits))
    return ops


def build_circuit(theta: float = 0.0) -> cirq.Circuit:
    qpe = phase_estimation()
    return cirq.Circuit([cirq.ry(theta).on(X), qpe, eigenvalue_rotation(), cirq.inverse(qpe)])


SIM = cirq.Simulator(dtype=np.complex128)


def state(theta: float) -> np.ndarray:
    return SIM.simulate(build_circuit(theta), qubit_order=Q).final_state_vector


def eigen_probs(theta: float) -> np.ndarray:
    c = cirq.Circuit([cirq.ry(theta).on(X), phase_estimation()])
    s = SIM.simulate(c, qubit_order=Q).final_state_vector.reshape(2, 4, 2)
    return np.sum(np.abs(s) ** 2, axis=(0, 2))


def solve(theta: float):
    return common.postselect(state(theta))


def solution_probs(theta: float) -> np.ndarray:
    return np.abs(solve(theta)[1]) ** 2


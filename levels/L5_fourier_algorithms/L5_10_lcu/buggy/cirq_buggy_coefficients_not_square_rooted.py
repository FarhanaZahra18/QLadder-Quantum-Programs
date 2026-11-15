"""L5-10 BUGGY (cirq): coefficients_not_square_rooted.

PREPARE loads amplitudes proportional to a_i instead of sqrt(a_i), so the index register has
probabilities a_i^2 / sum a_j^2. The circuit then block-encodes sum a_i^2 U_i / sum a_j^2, not M / lambda.
With equal coefficients the two are identical, so a test that only uses uniform weights cannot see the bug.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(3)
A0, A1, S = Q
SIM = cirq.Simulator(dtype=np.complex128)


def prepare(alphas):
    p = np.asarray(alphas, dtype=float) ** 2 / np.sum(np.asarray(alphas, dtype=float) ** 2)   # BUG: amplitudes a_i, not sqrt(a_i)
    t0, ta, tb = common.angles_from_probs(p)
    return [cirq.ry(t0).on(A0),
            cirq.ry(ta).on(A1).controlled_by(A0, control_values=[0]),
            cirq.ry(tb).on(A1).controlled_by(A0)]


def select():
    ops = []
    for i, gate in ((1, cirq.X), (2, cirq.Y), (3, cirq.Z)):
        bits = [int(c) for c in format(i, "02b")]
        ops.append(gate(S).controlled_by(A0, A1, control_values=bits))
    return ops


def lcu(alphas=common.ALPHAS) -> cirq.Circuit:
    prep = prepare(alphas)
    return cirq.Circuit([prep, select(), cirq.inverse(prep)])


def block(alphas=common.ALPHAS) -> np.ndarray:
    U = cirq.unitary(lcu(alphas))
    return common.lam(alphas) * U[:2, :2]


def apply(alphas, theta: float, phi: float):
    c = cirq.Circuit([cirq.ry(theta).on(S), cirq.Z(S) ** (phi / np.pi)]) + lcu(alphas)
    return common.postselect(SIM.simulate(c, qubit_order=Q).final_state_vector)


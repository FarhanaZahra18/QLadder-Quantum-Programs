"""L6-13 BUGGY (cirq): generator_never_updated.

The generator step computes the new angles but returns the old ones. Training still runs without errors and
the discriminator keeps learning: it gets better and better at telling real from fake, which can look like
progress. But the generated distribution never changes.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(3)
SIM = cirq.Simulator(dtype=np.complex128)


def generator(t):
    return [cirq.ry(t[0]).on(Q[0]), cirq.ry(t[1]).on(Q[1]), cirq.CNOT(Q[0], Q[1]),
            cirq.ry(t[2]).on(Q[0]), cirq.ry(t[3]).on(Q[1])]


def discriminator(phi):
    return [cirq.ry(a).on(Q[2]).controlled_by(Q[0], Q[1], control_values=[int(b) for b in x])
            for x, a in zip(common.OUTCOMES, phi)]


def _probs(ops) -> np.ndarray:
    return np.abs(SIM.simulate(cirq.Circuit(ops), qubit_order=Q).final_state_vector) ** 2


def gen_probs(t) -> np.ndarray:
    p = _probs(generator(t) + [cirq.I(Q[2])]).reshape(4, 2)
    return p.sum(axis=1)


def d_values(phi) -> np.ndarray:
    """D(x) for all 4 outcomes from one circuit (H H on the inputs): P(x, q2 = 1) = D(x) / 4."""
    return 4 * _probs([cirq.H(Q[0]), cirq.H(Q[1])] + discriminator(phi)).reshape(4, 2)[:, 1]


def fake_score(t, phi) -> float:
    return float(_probs(generator(t) + discriminator(phi)).reshape(4, 2)[:, 1].sum())


def generator_step(t, d):
    grad = common.shift_grad(gen_probs, t) @ np.log(d)
    new_t = t + common.LR_G * grad
    return t                       # BUG: returns the old angles, so the generator is never updated


def run():
    return common.train(gen_probs, d_values, generator_step)


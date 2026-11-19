"""L6-13 BUGGY (pennylane): generator_never_updated.

The generator step computes the new angles but returns the old ones. Training still runs without errors and
the discriminator keeps learning: it gets better and better at telling real from fake, which can look like
progress. But the generated distribution never changes.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=3)


def generator(t):
    qml.RY(t[0], wires=0)
    qml.RY(t[1], wires=1)
    qml.CNOT(wires=[0, 1])
    qml.RY(t[2], wires=0)
    qml.RY(t[3], wires=1)


def discriminator(phi):
    for x, angle in zip(common.OUTCOMES, phi):
        qml.ctrl(qml.RY(angle, wires=2), control=[0, 1], control_values=[int(b) for b in x])


@qml.qnode(dev)
def _gen(t):
    generator(t)
    return qml.probs(wires=[0, 1])


@qml.qnode(dev)
def _disc_all(phi):
    qml.Hadamard(wires=0)
    qml.Hadamard(wires=1)
    discriminator(phi)
    return qml.probs(wires=[0, 1, 2])


@qml.qnode(dev)
def _gan(t, phi):
    generator(t)
    discriminator(phi)
    return qml.probs(wires=2)


def gen_probs(t) -> np.ndarray:
    return np.asarray(_gen(np.asarray(t)))


def d_values(phi) -> np.ndarray:
    """D(x) for all 4 outcomes from one circuit (H H on the inputs): P(x, q2 = 1) = D(x) / 4."""
    return 4 * np.asarray(_disc_all(np.asarray(phi))).reshape(4, 2)[:, 1]


def fake_score(t, phi) -> float:
    return float(_gan(np.asarray(t), np.asarray(phi))[1])


def generator_step(t, d):
    grad = common.shift_grad(gen_probs, t) @ np.log(d)
    new_t = t + common.LR_G * grad
    return t                       # BUG: returns the old angles, so the generator is never updated


def run():
    return common.train(gen_probs, d_values, generator_step)


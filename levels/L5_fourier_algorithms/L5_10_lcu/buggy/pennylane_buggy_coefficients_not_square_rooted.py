"""L5-10 BUGGY (pennylane): coefficients_not_square_rooted.

PREPARE loads amplitudes proportional to a_i instead of sqrt(a_i), so the index register has
probabilities a_i^2 / sum a_j^2. The circuit then block-encodes sum a_i^2 U_i / sum a_j^2, not M / lambda.
With equal coefficients the two are identical, so a test that only uses uniform weights cannot see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A0, A1, S = 0, 1, 2
dev = qml.device("default.qubit", wires=3)


def prepare(alphas):
    p = np.asarray(alphas, dtype=float) ** 2 / np.sum(np.asarray(alphas, dtype=float) ** 2)   # BUG: amplitudes a_i, not sqrt(a_i)
    t0, ta, tb = common.angles_from_probs(p)
    qml.RY(t0, wires=A0)
    qml.ctrl(qml.RY(ta, wires=A1), control=A0, control_values=[0])
    qml.CRY(tb, wires=[A0, A1])


def select():
    for i, gate in ((1, qml.PauliX), (2, qml.PauliY), (3, qml.PauliZ)):
        bits = [int(c) for c in format(i, "02b")]
        qml.ctrl(gate(wires=S), control=[A0, A1], control_values=bits)


def lcu(alphas):
    prepare(alphas)
    select()
    qml.adjoint(prepare)(alphas)


def block(alphas=common.ALPHAS) -> np.ndarray:
    U = qml.matrix(lcu, wire_order=[0, 1, 2])(alphas)
    return common.lam(alphas) * np.asarray(U)[:2, :2]


@qml.qnode(dev)
def _run(alphas, theta, phi):
    qml.RY(theta, wires=S)
    qml.PhaseShift(phi, wires=S)
    lcu(alphas)
    return qml.state()


def apply(alphas, theta: float, phi: float):
    return common.postselect(np.asarray(_run(alphas, theta, phi)))


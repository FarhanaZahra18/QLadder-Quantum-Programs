"""L5-09 BUGGY (pennylane): eigenvalue_not_inverted.

The ancilla rotation uses sin = lambda / 3 instead of C / lambda, so the kept state is A b (normalised),
not A^-1 b. For this A, A^-1 is Z A Z / det, so |A b| and |A^-1 b| have the same probabilities
whenever b is |0>, |1> or an eigenvector of A. The signs, P(ancilla = 1) or a general b reveal it.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ANC, CLOCK, X = 0, [1, 2], 3
NC = common.N_CLOCK
dev = qml.device("default.qubit", wires=4)


def phase_estimation():
    for c in CLOCK:
        qml.Hadamard(wires=c)
    for j, c in enumerate(CLOCK):
        tp = common.T_EVOL * 2 ** (NC - 1 - j)
        qml.PhaseShift(1.5 * tp, wires=c)
        qml.CRX(-tp, wires=[c, X])
    qml.adjoint(qml.QFT)(wires=CLOCK)


def eigenvalue_rotation():
    for m in range(1, 2 ** NC):
        theta = 2 * np.arcsin(m / (2 ** NC - 1))          # BUG: rotation grows with lambda, so the circuit computes A b, not A^-1 b
        bits = [int(c) for c in format(m, f"0{NC}b")]
        qml.ctrl(qml.RY(theta, wires=ANC), control=CLOCK, control_values=bits)


@qml.qnode(dev)
def _hhl(theta):
    qml.RY(theta, wires=X)
    phase_estimation()
    eigenvalue_rotation()
    qml.adjoint(phase_estimation)()
    return qml.state()


@qml.qnode(dev)
def _qpe_only(theta):
    qml.RY(theta, wires=X)
    phase_estimation()
    return qml.probs(wires=CLOCK)


def state(theta: float) -> np.ndarray:
    return np.asarray(_hhl(theta))


def eigen_probs(theta: float) -> np.ndarray:
    return np.asarray(_qpe_only(theta))


def solve(theta: float):
    return common.postselect(state(theta))


def solution_probs(theta: float) -> np.ndarray:
    return np.abs(solve(theta)[1]) ** 2


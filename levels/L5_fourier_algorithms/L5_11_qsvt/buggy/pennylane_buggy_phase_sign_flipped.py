"""L5-11 BUGGY (pennylane): phase_sign_flipped.

Every projector phase is applied as exp(-i phi (2 Pi - I)), i.e. the QSP phases are negated.
The block becomes conj(P)(H) instead of P(H): each eigenvalue gets the complex conjugate of the right value.
|P| is unchanged, so every success probability is unchanged, and for all-pi/2 phases (Chebyshev)
the block is identical for odd d and only off by a sign for even d.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A0, A1, S = 0, 1, 2
WIRES = [0, 1, 2]


def prepare():
    t0, ta, tb = common.PREP_ANGLES
    qml.RY(t0, wires=A0)
    qml.ctrl(qml.RY(ta, wires=A1), control=A0, control_values=[0])
    qml.CRY(tb, wires=[A0, A1])


def block_encoding():
    prepare()
    for i, gate in ((1, qml.PauliX), (2, qml.PauliY), (3, qml.PauliZ)):
        qml.ctrl(gate(wires=S), control=[A0, A1], control_values=[int(c) for c in format(i, "02b")])
    qml.adjoint(prepare)()


def projector_phase(phi: float):
    angle = -2 * phi          # BUG: phase sign flipped, applies exp(-i phi (2 Pi - I))
    qml.PauliX(A0)
    qml.PauliX(A1)
    qml.ControlledPhaseShift(angle, wires=[A0, A1])
    qml.PauliX(A0)
    qml.PauliX(A1)
    qml.GlobalPhase(angle / 2, wires=WIRES)


def qsvt(phases):
    projector_phase(phases[-1])
    for phi in reversed(phases[:-1]):
        block_encoding()
        projector_phase(phi)


def qsvt_block(phases) -> np.ndarray:
    return np.asarray(qml.matrix(qsvt, wire_order=WIRES)(phases))[:2, :2]


def encoded_matrix() -> np.ndarray:
    return np.asarray(qml.matrix(block_encoding, wire_order=WIRES)())[:2, :2]


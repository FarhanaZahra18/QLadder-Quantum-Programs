"""L10-04 BUGGY (pennylane): phase_sign_flipped.

The program applies RZ(-phi) instead of RZ(phi), so the relative phase is -phi. Norm, ZZ, probabilities and
<XX> (cos is even) are unchanged, and the round trip uses the same wrong circuit, so it returns |00> anyway.
Only a property that pins the full state (or an odd function of phi such as <XY>) catches it.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l10_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)


def program(theta, phi):
    qml.RY(theta, wires=0)
    qml.CNOT(wires=[0, 1])
    qml.RZ(-phi, wires=1)                                         # BUG: sign of phi


@qml.qnode(dev)
def _state(theta, phi):
    program(theta, phi)
    return qml.state()


@qml.qnode(dev)
def _round_trip(theta, phi):
    program(theta, phi)
    qml.adjoint(program)(theta, phi)
    return qml.state()


def state(theta, phi) -> np.ndarray:
    return np.asarray(_state(theta, phi))


def round_trip(theta, phi) -> np.ndarray:
    return np.asarray(_round_trip(theta, phi))


def check(prop, theta, phi) -> bool:
    return common.holds(prop, state(theta, phi), theta, phi, round_trip(theta, phi))

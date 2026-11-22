"""L8-10 BUGGY (pennylane): kickback_missing.

The frame after the CNOT is propagated without phase kickback: Z on the target stays Z_t instead of becoming
Z_c Z_t. For the 8 frames with Z or Y on the target the "twirled" circuit is no longer the CNOT.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)
GATE = {1: qml.PauliX, 2: qml.PauliY, 3: qml.PauliZ}


def propagate(a: int, b: int):
    """(P_a on control, P_b on target) -> the pair after the CNOT, via (x, z) bits: X_c -> X_c X_t, Z_t -> Z_c Z_t."""
    xc, zc = a in (1, 2), a in (2, 3)
    xt, zt = b in (1, 2), b in (2, 3)
    xt, zc = xt ^ xc, zc                                          # BUG: Z_t should also flip Z on the control
    code = lambda x, z: {(0, 0): 0, (1, 0): 1, (1, 1): 2, (0, 1): 3}[(int(x), int(z))]
    return code(xc, zc), code(xt, zt)


def _pauli(a, b):
    if a:
        GATE[a](wires=0)
    if b:
        GATE[b](wires=1)


@qml.qnode(dev)
def _circuit(layers, frames, eps):
    qml.RY(common.THETAS[0], wires=0)
    qml.RY(common.THETAS[1], wires=1)
    for k in range(layers):
        if frames:
            _pauli(*frames[k])
        qml.CNOT(wires=[0, 1])
        if eps:
            qml.RX(eps, wires=1)                                  # coherent error of this CNOT
        if frames:
            _pauli(*propagate(*frames[k]))
    return qml.state()


def state(layers, frames=None, eps=common.EPS) -> np.ndarray:
    return np.asarray(_circuit(layers, frames, eps))              # wire 0 is the leftmost bit


def infidelity(layers, frame_list=None, eps=common.EPS) -> float:
    """frame_list None: coherent (no twirl). Otherwise the average over the listed frame sequences."""
    psi = common.ideal_state(layers)
    states = [state(layers, None, eps)] if frame_list is None else [state(layers, f, eps) for f in frame_list]
    return 1 - common.fidelity_of_average(psi, states)


def twirled(layers, eps=common.EPS) -> float:
    return infidelity(layers, common.sample_frames(layers), eps)

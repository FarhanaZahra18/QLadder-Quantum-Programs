"""L6-14 BUGGY (pennylane): trash_not_reset.

The decoder acts on the latent qubit q0 and the OLD trash qubit q1 instead of a fresh |0>. Then
U^dagger exactly undoes U, so the "reconstruction" is perfect for any encoder, trained or not, because the
information in the trash qubit was never thrown away. Nothing was compressed.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_14_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DECODE_WIRES = (0, 1)                 # BUG: decode onto the old trash qubit q1, which was never reset
dev = qml.device("default.qubit", wires=3)


def prepare(a):
    qml.RY(2 * a, wires=0)
    qml.CNOT(wires=[0, 1])


def encoder(t, wires=(0, 1)):
    w0, w1 = wires
    qml.RY(t[0], wires=w0)
    qml.RY(t[1], wires=w1)
    qml.CNOT(wires=[w0, w1])
    qml.RY(t[2], wires=w0)
    qml.RY(t[3], wires=w1)


@qml.qnode(dev)
def _trash(t, a):
    prepare(a)
    encoder(t)
    return qml.probs(wires=1)


@qml.qnode(dev)
def autoencoder(t, a):
    prepare(a)
    encoder(t)
    qml.adjoint(encoder)(t, wires=DECODE_WIRES)
    return qml.state()


def trash_p0(t, a) -> float:
    return float(_trash(np.asarray(t), a)[0])


def reconstruction_fidelity(t, a) -> float:
    return common.reduced_fidelity(np.asarray(autoencoder(np.asarray(t), a)), common.psi(a), keep=DECODE_WIRES)


def run():
    return common.train(trash_p0)


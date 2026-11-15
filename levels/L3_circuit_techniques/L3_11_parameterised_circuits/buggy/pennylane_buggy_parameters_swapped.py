"""L3-11 BUGGY (pennylane): parameters_swapped.

The values for theta and phi are bound to the wrong parameters. <Z> = cos(theta) cos(phi)
is symmetric, so <Z> and its gradient look perfect; only an asymmetric observable (<X>) shows it.
"""
import importlib.util
from pathlib import Path

import pennylane as qml
from pennylane import numpy as pnp

_spec = importlib.util.spec_from_file_location("l3_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

dev = qml.device("default.qubit", wires=1)


def _ops(params):
    phi, theta = params[0], params[1]  # BUG: parameters unpacked in the wrong order
    qml.RX(phi, wires=0)
    qml.RY(theta, wires=0)


@qml.qnode(dev)
def z_node(params):
    _ops(params)
    return qml.expval(qml.PauliZ(0))


@qml.qnode(dev)
def x_node(params):
    _ops(params)
    return qml.expval(qml.PauliX(0))


def expectations(theta: float, phi: float) -> tuple[float, float]:
    p = pnp.array([theta, phi])
    return float(z_node(p)), float(x_node(p))


def exp_z(theta, phi):
    return expectations(theta, phi)[0]


def gradient(theta: float, phi: float):
    return common.parameter_shift(exp_z, theta, phi)


def autograd_gradient(theta: float, phi: float):
    return tuple(float(v) for v in qml.grad(z_node)(pnp.array([theta, phi], requires_grad=True)))

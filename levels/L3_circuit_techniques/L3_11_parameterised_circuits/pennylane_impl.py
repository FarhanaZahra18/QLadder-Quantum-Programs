"""L3-11 Parameterised circuits (PennyLane).

In PennyLane the QNode's arguments ARE the parameters: no binding step.
qml.grad gives the gradient directly; here we also compute it with the parameter-shift rule.
"""
import importlib.util
from pathlib import Path

import pennylane as qml
from pennylane import numpy as pnp

_spec = importlib.util.spec_from_file_location("l3_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

dev = qml.device("default.qubit", wires=1)


def _ops(params):
    theta, phi = params[0], params[1]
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


if __name__ == "__main__":
    print(qml.draw(z_node)(pnp.array([0.3, 1.1])))
    print("theta | phi  | <Z>    <X>    | exact <Z>  <X>")
    for theta, phi in [(0, 0), (pnp.pi / 2, 0), (0.3, 1.1), (1.1, 0.3)]:
        z, x = expectations(theta, phi)
        print(f"{theta:.2f}  | {phi:.2f} | {z:+.3f} {x:+.3f} | {common.exp_z(theta, phi):+.3f}     {common.exp_x(theta, phi):+.3f}")
    g, a = gradient(0.3, 1.1), autograd_gradient(0.3, 1.1)
    print(f"parameter-shift gradient: ({g[0]:+.4f}, {g[1]:+.4f})   qml.grad: ({a[0]:+.4f}, {a[1]:+.4f})")

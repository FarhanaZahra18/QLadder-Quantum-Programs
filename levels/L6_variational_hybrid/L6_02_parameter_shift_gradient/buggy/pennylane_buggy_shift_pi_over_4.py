"""L6-02 BUGGY (pennylane): shift_pi_over_4.

The parameter shift uses s = pi/4 but keeps the divisor 2 (the pi/2 rule). The general rule divides by
2 sin(s), so every gradient comes out sin(pi/4) = 0.707 times too small. The direction is still right:
zero gradients stay zero and gradient descent still reaches the minimum, only more slowly.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml
from pennylane import numpy as pnp

_spec = importlib.util.spec_from_file_location("l6_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
H = qml.Hamiltonian([common.COEFFS["Z"], common.COEFFS["X"]], [qml.PauliZ(0), qml.PauliX(0)])


@qml.qnode(qml.device("default.qubit", wires=1))
def circuit(params):
    qml.RY(params[0], wires=0)
    qml.RX(params[1], wires=0)
    return qml.expval(H)


def expval(params) -> float:
    return float(circuit(np.asarray(params, dtype=float)))


def param_shift_grad(params) -> np.ndarray:
    p = np.asarray(params, dtype=float)
    s = np.pi / 4                   # BUG: shift pi/4 but still divide by 2 (needs 2 sin(pi/4))
    grad = []
    for e in np.eye(len(p)):
        grad.append((expval(p + s * e) - expval(p - s * e)) / 2)
    return np.array(grad)


def native_grad(params) -> np.ndarray:
    """PennyLane's built-in gradient, for comparison."""
    return np.asarray(qml.grad(circuit)(pnp.array(params, dtype=float, requires_grad=True)))


def descend():
    return common.gradient_descent(param_shift_grad, expval)


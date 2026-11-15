"""L6-02 Parameter-shift gradient (PennyLane). Same rule as qiskit_impl.py, written by hand,
then checked against PennyLane's own gradient (qml.grad on a QNode, autodiff on the simulator).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml
from pennylane import numpy as pnp

_spec = importlib.util.spec_from_file_location("l6_02_common", Path(__file__).parent / "common.py")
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
    s = common.SHIFT
    grad = []
    for e in np.eye(len(p)):
        grad.append((expval(p + s * e) - expval(p - s * e)) / 2)
    return np.array(grad)


def native_grad(params) -> np.ndarray:
    """PennyLane's built-in gradient, for comparison."""
    return np.asarray(qml.grad(circuit)(pnp.array(params, dtype=float, requires_grad=True)))


def descend():
    return common.gradient_descent(param_shift_grad, expval)


if __name__ == "__main__":
    print(qml.draw(circuit)(np.array(common.POINTS[0])))
    print("(a, b)          | <H>     | parameter shift      | qml.grad")
    for pt in common.POINTS:
        print(f"{str(pt):15} | {expval(pt):+.4f} | {np.round(param_shift_grad(pt), 6)!s:20} | {np.round(native_grad(pt), 6)}")
    h = descend()
    print("gradient descent <H>:", ", ".join(f"{h[i]:+.4f}" for i in (0, 5, 10, 20, 40, 60)))

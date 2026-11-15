"""L6-02 BUGGY (cirq): shift_pi_over_4.

The parameter shift uses s = pi/4 but keeps the divisor 2 (the pi/2 rule). The general rule divides by
2 sin(s), so every gradient comes out sin(pi/4) = 0.707 times too small. The direction is still right:
zero gradients stay zero and gradient descent still reaches the minimum, only more slowly.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.Simulator(dtype=np.complex128)
H = common.COEFFS["Z"] * cirq.Z(Q) + common.COEFFS["X"] * cirq.X(Q)


def build_circuit(params=common.POINTS[0]) -> cirq.Circuit:
    a, b = params
    return cirq.Circuit([cirq.ry(a).on(Q), cirq.rx(b).on(Q)])


def expval(params) -> float:
    return float(np.real(SIM.simulate_expectation_values(build_circuit(params), observables=[H])[0]))


def param_shift_grad(params) -> np.ndarray:
    p = np.asarray(params, dtype=float)
    s = np.pi / 4                   # BUG: shift pi/4 but still divide by 2 (needs 2 sin(pi/4))
    grad = []
    for e in np.eye(len(p)):
        grad.append((expval(p + s * e) - expval(p - s * e)) / 2)
    return np.array(grad)


def descend():
    return common.gradient_descent(param_shift_grad, expval)


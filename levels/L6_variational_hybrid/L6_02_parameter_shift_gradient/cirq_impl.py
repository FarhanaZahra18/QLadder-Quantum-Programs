"""L6-02 Parameter-shift gradient (Cirq). Same rule as qiskit_impl.py; <H> from simulate_expectation_values."""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_02_common", Path(__file__).parent / "common.py")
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
    s = common.SHIFT
    grad = []
    for e in np.eye(len(p)):
        grad.append((expval(p + s * e) - expval(p - s * e)) / 2)
    return np.array(grad)


def descend():
    return common.gradient_descent(param_shift_grad, expval)


if __name__ == "__main__":
    print(build_circuit())
    print("(a, b)          | <H>     | parameter shift      | analytic")
    for pt in common.POINTS:
        print(f"{str(pt):15} | {expval(pt):+.4f} | {np.round(param_shift_grad(pt), 6)!s:20} | {np.round(common.analytic_grad(pt), 6)}")
    h = descend()
    print("gradient descent <H>:", ", ".join(f"{h[i]:+.4f}" for i in (0, 5, 10, 20, 40, 60)))

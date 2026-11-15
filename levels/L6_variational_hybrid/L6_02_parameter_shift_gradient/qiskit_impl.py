"""L6-02 Parameter-shift gradient (Qiskit).

For RY(a) RX(b)|0> and H = 0.6 Z + 0.8 X, compute d<H>/da and d<H>/db from two extra circuit runs per
parameter: shift that angle by +pi/2 and -pi/2, subtract, divide by 2. Exact, not a finite difference.
Then use the gradient for plain gradient descent down to the ground energy -1.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
H = SparsePauliOp.from_list([(p, c) for p, c in common.COEFFS.items()])


def build_circuit(params=common.POINTS[0]) -> QuantumCircuit:
    a, b = params
    qc = QuantumCircuit(1)
    qc.ry(a, 0)
    qc.rx(b, 0)
    return qc


def expval(params) -> float:
    return float(np.real(Statevector.from_instruction(build_circuit(params)).expectation_value(H)))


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
    print(build_circuit().draw())
    print("H = 0.6 Z + 0.8 X,  f(a, b) = 0.6 cos a cos b + 0.8 sin a")
    print("(a, b)          | <H>     | parameter shift      | analytic             | finite difference")
    for pt in common.POINTS:
        print(f"{str(pt):15} | {expval(pt):+.4f} | {np.round(param_shift_grad(pt), 6)!s:20} | "
              f"{np.round(common.analytic_grad(pt), 6)!s:20} | {np.round(common.finite_diff_grad(pt), 6)}")
    h = descend()
    print(f"gradient descent from {common.START}, lr {common.LR}: <H> = "
          + ", ".join(f"{h[i]:+.4f}" for i in (0, 5, 10, 20, 40, 60)) + f"  (steps 0, 5, 10, 20, 40, 60; minimum {common.E_MIN})")

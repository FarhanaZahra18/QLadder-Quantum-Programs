"""L5-10 Linear combination of unitaries, LCU (Cirq). Same steps as qiskit_impl.py.
SELECT: cirq.X(s).controlled_by(a0, a1, control_values=bits). UNPREPARE: cirq.inverse(prepare(...)).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(3)
A0, A1, S = Q
SIM = cirq.Simulator(dtype=np.complex128)


def prepare(alphas):
    p = np.asarray(alphas, dtype=float) / np.sum(alphas)
    t0, ta, tb = common.angles_from_probs(p)
    return [cirq.ry(t0).on(A0),
            cirq.ry(ta).on(A1).controlled_by(A0, control_values=[0]),
            cirq.ry(tb).on(A1).controlled_by(A0)]


def select():
    ops = []
    for i, gate in ((1, cirq.X), (2, cirq.Y), (3, cirq.Z)):
        bits = [int(c) for c in format(i, "02b")]
        ops.append(gate(S).controlled_by(A0, A1, control_values=bits))
    return ops


def lcu(alphas=common.ALPHAS) -> cirq.Circuit:
    prep = prepare(alphas)
    return cirq.Circuit([prep, select(), cirq.inverse(prep)])


def block(alphas=common.ALPHAS) -> np.ndarray:
    U = cirq.unitary(lcu(alphas))
    return common.lam(alphas) * U[:2, :2]


def apply(alphas, theta: float, phi: float):
    c = cirq.Circuit([cirq.ry(theta).on(S), cirq.Z(S) ** (phi / np.pi)]) + lcu(alphas)
    return common.postselect(SIM.simulate(c, qubit_order=Q).final_state_vector)


if __name__ == "__main__":
    print(lcu())
    print("lambda x block of the circuit:\n", np.round(block(), 4))
    print("input (theta, phi) | P(index 00) | classical P | fidelity with M psi")
    for t, f in common.INPUTS:
        p, out = apply(common.ALPHAS, t, f)
        pc, vc = common.classical_apply(common.ALPHAS, t, f)
        print(f"({t:+.3f}, {f:+.3f})    | {p:.4f}      | {pc:.4f}      | {common.fidelity(out, vc):.6f}")

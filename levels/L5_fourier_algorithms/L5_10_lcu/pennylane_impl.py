"""L5-10 Linear combination of unitaries, LCU (PennyLane). Same steps as qiskit_impl.py, built by hand
(PennyLane also has qml.PrepSelPrep, which does the same thing as one template).
SELECT: qml.ctrl(qml.PauliX(2), control=[0, 1], control_values=bits). UNPREPARE: qml.adjoint(prepare)(alphas).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A0, A1, S = 0, 1, 2
dev = qml.device("default.qubit", wires=3)


def prepare(alphas):
    p = np.asarray(alphas, dtype=float) / np.sum(alphas)
    t0, ta, tb = common.angles_from_probs(p)
    qml.RY(t0, wires=A0)
    qml.ctrl(qml.RY(ta, wires=A1), control=A0, control_values=[0])
    qml.CRY(tb, wires=[A0, A1])


def select():
    for i, gate in ((1, qml.PauliX), (2, qml.PauliY), (3, qml.PauliZ)):
        bits = [int(c) for c in format(i, "02b")]
        qml.ctrl(gate(wires=S), control=[A0, A1], control_values=bits)


def lcu(alphas):
    prepare(alphas)
    select()
    qml.adjoint(prepare)(alphas)


def block(alphas=common.ALPHAS) -> np.ndarray:
    U = qml.matrix(lcu, wire_order=[0, 1, 2])(alphas)
    return common.lam(alphas) * np.asarray(U)[:2, :2]


@qml.qnode(dev)
def _run(alphas, theta, phi):
    qml.RY(theta, wires=S)
    qml.PhaseShift(phi, wires=S)
    lcu(alphas)
    return qml.state()


def apply(alphas, theta: float, phi: float):
    return common.postselect(np.asarray(_run(alphas, theta, phi)))


if __name__ == "__main__":
    print(qml.draw(_run)(common.ALPHAS, 0.0, 0.0))
    print("lambda x block of the circuit:\n", np.round(block(), 4))
    print("input (theta, phi) | P(index 00) | classical P | fidelity with M psi")
    for t, f in common.INPUTS:
        p, out = apply(common.ALPHAS, t, f)
        pc, vc = common.classical_apply(common.ALPHAS, t, f)
        print(f"({t:+.3f}, {f:+.3f})    | {p:.4f}      | {pc:.4f}      | {common.fidelity(out, vc):.6f}")

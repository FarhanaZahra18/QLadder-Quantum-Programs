"""L5-09 HHL for a 2x2 system (PennyLane). Same steps as qiskit_impl.py.
Controlled rotation: qml.ctrl(qml.RY(...), control=clock, control_values=bits of m).
Undoing phase estimation: qml.adjoint(phase_estimation)().
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ANC, CLOCK, X = 0, [1, 2], 3
NC = common.N_CLOCK
dev = qml.device("default.qubit", wires=4)


def phase_estimation():
    for c in CLOCK:
        qml.Hadamard(wires=c)
    for j, c in enumerate(CLOCK):
        tp = common.T_EVOL * 2 ** (NC - 1 - j)
        qml.PhaseShift(1.5 * tp, wires=c)
        qml.CRX(-tp, wires=[c, X])
    qml.adjoint(qml.QFT)(wires=CLOCK)


def eigenvalue_rotation():
    for m in range(1, 2 ** NC):
        theta = 2 * np.arcsin(common.C / m)
        bits = [int(c) for c in format(m, f"0{NC}b")]
        qml.ctrl(qml.RY(theta, wires=ANC), control=CLOCK, control_values=bits)


@qml.qnode(dev)
def _hhl(theta):
    qml.RY(theta, wires=X)
    phase_estimation()
    eigenvalue_rotation()
    qml.adjoint(phase_estimation)()
    return qml.state()


@qml.qnode(dev)
def _qpe_only(theta):
    qml.RY(theta, wires=X)
    phase_estimation()
    return qml.probs(wires=CLOCK)


def state(theta: float) -> np.ndarray:
    return np.asarray(_hhl(theta))


def eigen_probs(theta: float) -> np.ndarray:
    return np.asarray(_qpe_only(theta))


def solve(theta: float):
    return common.postselect(state(theta))


def solution_probs(theta: float) -> np.ndarray:
    return np.abs(solve(theta)[1]) ** 2


if __name__ == "__main__":
    print(qml.draw(_hhl)(np.pi / 3))
    print("theta   | P(anc=1) | x from HHL          | x classical         | fidelity")
    for t in common.THETAS:
        p1, x, _ = solve(t)
        xc = common.classical_solution(t)
        x = (x * np.exp(-1j * np.angle(np.vdot(xc, x)))).real
        print(f"{t:+.3f}  | {p1:.4f}   | {np.round(x, 4)!s:19} | {np.round(xc, 4)!s:19} | {common.fidelity(x, t):.6f}")

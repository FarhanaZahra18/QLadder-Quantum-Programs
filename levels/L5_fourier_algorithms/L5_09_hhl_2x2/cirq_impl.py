"""L5-09 HHL for a 2x2 system (Cirq). Same steps as qiskit_impl.py.
Controlled phase: cirq.Z ** (phi / pi) on the clock qubit. Controlled rotation: .controlled_by(..., control_values=...).
Undoing phase estimation: cirq.inverse(...).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(4)
ANC, CLOCK, X = Q[0], Q[1:3], Q[3]
NC = common.N_CLOCK


def phase_estimation():
    ops = [cirq.H.on_each(*CLOCK)]
    for j, c in enumerate(CLOCK):
        tp = common.T_EVOL * 2 ** (NC - 1 - j)
        ops += [cirq.Z(c) ** (1.5 * tp / np.pi), cirq.rx(-tp).on(X).controlled_by(c)]
    ops.append(cirq.qft(*CLOCK, inverse=True))
    return ops


def eigenvalue_rotation():
    ops = []
    for m in range(1, 2 ** NC):
        theta = 2 * np.arcsin(common.C / m)
        bits = [int(c) for c in format(m, f"0{NC}b")]
        ops.append(cirq.ry(theta).on(ANC).controlled_by(*CLOCK, control_values=bits))
    return ops


def build_circuit(theta: float = 0.0) -> cirq.Circuit:
    qpe = phase_estimation()
    return cirq.Circuit([cirq.ry(theta).on(X), qpe, eigenvalue_rotation(), cirq.inverse(qpe)])


SIM = cirq.Simulator(dtype=np.complex128)


def state(theta: float) -> np.ndarray:
    return SIM.simulate(build_circuit(theta), qubit_order=Q).final_state_vector


def eigen_probs(theta: float) -> np.ndarray:
    c = cirq.Circuit([cirq.ry(theta).on(X), phase_estimation()])
    s = SIM.simulate(c, qubit_order=Q).final_state_vector.reshape(2, 4, 2)
    return np.sum(np.abs(s) ** 2, axis=(0, 2))


def solve(theta: float):
    return common.postselect(state(theta))


def solution_probs(theta: float) -> np.ndarray:
    return np.abs(solve(theta)[1]) ** 2


if __name__ == "__main__":
    print(build_circuit(np.pi / 3))
    print("theta   | P(anc=1) | x from HHL          | x classical         | fidelity")
    for t in common.THETAS:
        p1, x, _ = solve(t)
        xc = common.classical_solution(t)
        x = (x * np.exp(-1j * np.angle(np.vdot(xc, x)))).real
        print(f"{t:+.3f}  | {p1:.4f}   | {np.round(x, 4)!s:19} | {np.round(xc, 4)!s:19} | {common.fidelity(x, t):.6f}")

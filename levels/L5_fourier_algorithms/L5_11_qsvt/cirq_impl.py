"""L5-11 Block encoding and QSVT (Cirq). Same construction as qiskit_impl.py.
Projector phase: X X, cirq.CZ ** (2 phi / pi), X X, cirq.global_phase_operation(e^{-i phi}).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(3)
A0, A1, S = Q


def prepare():
    t0, ta, tb = common.PREP_ANGLES
    return [cirq.ry(t0).on(A0),
            cirq.ry(ta).on(A1).controlled_by(A0, control_values=[0]),
            cirq.ry(tb).on(A1).controlled_by(A0)]


def block_encoding():
    ops = list(prepare())
    for i, gate in ((1, cirq.X), (2, cirq.Y), (3, cirq.Z)):
        ops.append(gate(S).controlled_by(A0, A1, control_values=[int(c) for c in format(i, "02b")]))
    ops += cirq.inverse(prepare())
    return ops


def projector_phase(phi: float):
    angle = 2 * phi
    return [cirq.X(A0), cirq.X(A1), cirq.CZ(A0, A1) ** (angle / np.pi), cirq.X(A0), cirq.X(A1),
            cirq.global_phase_operation(np.exp(-0.5j * angle))]


def qsvt(phases) -> cirq.Circuit:
    ops = projector_phase(phases[-1])
    for phi in reversed(phases[:-1]):
        ops += block_encoding() + projector_phase(phi)
    return cirq.Circuit(ops)


def qsvt_block(phases) -> np.ndarray:
    return cirq.unitary(qsvt(phases))[:2, :2]


def encoded_matrix() -> np.ndarray:
    return cirq.unitary(cirq.Circuit(block_encoding()))[:2, :2]


if __name__ == "__main__":
    print(qsvt([0.5, 0.5]))
    print("block of U equals H:", np.allclose(encoded_matrix(), common.H))
    print("d | all phases pi/2: max |block - i^(d+1) T_d(H)|")
    for d in range(1, 5):
        err = np.abs(qsvt_block([np.pi / 2] * (d + 1)) - 1j ** (d + 1) * common.chebyshev_matrix(d)).max()
        print(f"{d} | {err:.2e}")
    print("phases                         | max |QSVT block - QSP prediction|")
    for ph in common.PHASE_SETS:
        print(f"{str(np.round(ph, 3)):30} | {np.abs(qsvt_block(ph) - common.reference_block(ph)).max():.2e}")

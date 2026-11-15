"""L5-11 Block encoding and QSVT (PennyLane). Same construction as qiskit_impl.py, built by hand
(PennyLane also has qml.qsvt / qml.QSVT templates with their own phase conventions; not used here).
Projector phase: X X, qml.ControlledPhaseShift(2 phi), X X, qml.GlobalPhase(phi)  (GlobalPhase(x) = e^{-ix}).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A0, A1, S = 0, 1, 2
WIRES = [0, 1, 2]


def prepare():
    t0, ta, tb = common.PREP_ANGLES
    qml.RY(t0, wires=A0)
    qml.ctrl(qml.RY(ta, wires=A1), control=A0, control_values=[0])
    qml.CRY(tb, wires=[A0, A1])


def block_encoding():
    prepare()
    for i, gate in ((1, qml.PauliX), (2, qml.PauliY), (3, qml.PauliZ)):
        qml.ctrl(gate(wires=S), control=[A0, A1], control_values=[int(c) for c in format(i, "02b")])
    qml.adjoint(prepare)()


def projector_phase(phi: float):
    angle = 2 * phi
    qml.PauliX(A0)
    qml.PauliX(A1)
    qml.ControlledPhaseShift(angle, wires=[A0, A1])
    qml.PauliX(A0)
    qml.PauliX(A1)
    qml.GlobalPhase(angle / 2, wires=WIRES)


def qsvt(phases):
    projector_phase(phases[-1])
    for phi in reversed(phases[:-1]):
        block_encoding()
        projector_phase(phi)


def qsvt_block(phases) -> np.ndarray:
    return np.asarray(qml.matrix(qsvt, wire_order=WIRES)(phases))[:2, :2]


def encoded_matrix() -> np.ndarray:
    return np.asarray(qml.matrix(block_encoding, wire_order=WIRES)())[:2, :2]


if __name__ == "__main__":
    print(qml.draw(qsvt, wire_order=WIRES)([0.5, 0.5]))
    print("block of U equals H:", np.allclose(encoded_matrix(), common.H))
    print("d | all phases pi/2: max |block - i^(d+1) T_d(H)|")
    for d in range(1, 5):
        err = np.abs(qsvt_block([np.pi / 2] * (d + 1)) - 1j ** (d + 1) * common.chebyshev_matrix(d)).max()
        print(f"{d} | {err:.2e}")
    print("phases                         | max |QSVT block - QSP prediction|")
    for ph in common.PHASE_SETS:
        print(f"{str(np.round(ph, 3)):30} | {np.abs(qsvt_block(ph) - common.reference_block(ph)).max():.2e}")

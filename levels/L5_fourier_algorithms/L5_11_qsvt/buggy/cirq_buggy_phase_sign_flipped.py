"""L5-11 BUGGY (cirq): phase_sign_flipped.

Every projector phase is applied as exp(-i phi (2 Pi - I)), i.e. the QSP phases are negated.
The block becomes conj(P)(H) instead of P(H): each eigenvalue gets the complex conjugate of the right value.
|P| is unchanged, so every success probability is unchanged, and for all-pi/2 phases (Chebyshev)
the block is identical for odd d and only off by a sign for even d.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_11_common", Path(__file__).parent.parent / "common.py")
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
    angle = -2 * phi          # BUG: phase sign flipped, applies exp(-i phi (2 Pi - I))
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


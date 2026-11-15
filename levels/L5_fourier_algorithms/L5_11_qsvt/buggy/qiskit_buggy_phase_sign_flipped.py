"""L5-11 BUGGY (qiskit): phase_sign_flipped.

Every projector phase is applied as exp(-i phi (2 Pi - I)), i.e. the QSP phases are negated.
The block becomes conj(P)(H) instead of P(H): each eigenvalue gets the complex conjugate of the right value.
|P| is unchanged, so every success probability is unchanged, and for all-pi/2 phases (Chebyshev)
the block is identical for odd d and only off by a sign for even d.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, YGate, ZGate
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l5_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A0, A1, S = 0, 1, 2


def block_encoding() -> QuantumCircuit:
    t0, ta, tb = common.PREP_ANGLES
    prep = QuantumCircuit(3, name="PREP")
    prep.ry(t0, A0)
    prep.cry(ta, A0, A1, ctrl_state=0)
    prep.cry(tb, A0, A1)
    qc = QuantumCircuit(3, name="U")
    qc.compose(prep, inplace=True)
    for i, gate in ((1, XGate()), (2, YGate()), (3, ZGate())):
        qc.append(gate.control(2, ctrl_state=int(format(i, "02b")[::-1], 2), annotated=True), [A0, A1, S])
    qc.compose(prep.inverse(), inplace=True)
    return qc


def projector_phase(qc, phi: float):
    """exp(i phi (2|00><00| - I)) on the index qubits."""
    angle = -2 * phi          # BUG: phase sign flipped, applies exp(-i phi (2 Pi - I))
    qc.x([A0, A1])
    qc.cp(angle, A0, A1)
    qc.x([A0, A1])
    qc.global_phase -= angle / 2


def qsvt(phases) -> QuantumCircuit:
    U = block_encoding()
    qc = QuantumCircuit(3)
    projector_phase(qc, phases[-1])                # rightmost operator acts first
    for phi in reversed(phases[:-1]):
        qc.compose(U, inplace=True)
        projector_phase(qc, phi)
    return qc


def build_circuit(phases=common.PHASE_SETS[1]) -> QuantumCircuit:
    return qsvt(phases)


def top_block(qc: QuantumCircuit) -> np.ndarray:
    return Operator(qc).reverse_qargs().data[:2, :2]


def qsvt_block(phases) -> np.ndarray:
    return top_block(qsvt(phases))


def encoded_matrix() -> np.ndarray:
    return top_block(block_encoding())


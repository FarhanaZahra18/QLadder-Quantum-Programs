"""L5-10 BUGGY (qiskit): coefficients_not_square_rooted.

PREPARE loads amplitudes proportional to a_i instead of sqrt(a_i), so the index register has
probabilities a_i^2 / sum a_j^2. The circuit then block-encodes sum a_i^2 U_i / sum a_j^2, not M / lambda.
With equal coefficients the two are identical, so a test that only uses uniform weights cannot see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, YGate, ZGate
from qiskit.quantum_info import Operator, Statevector

_spec = importlib.util.spec_from_file_location("l5_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A0, A1, S = 0, 1, 2


def prepare(alphas) -> QuantumCircuit:
    p = np.asarray(alphas, dtype=float) ** 2 / np.sum(np.asarray(alphas, dtype=float) ** 2)   # BUG: amplitudes a_i, not sqrt(a_i)
    t0, ta, tb = common.angles_from_probs(p)
    qc = QuantumCircuit(3, name="PREP")
    qc.ry(t0, A0)
    qc.cry(ta, A0, A1, ctrl_state=0)
    qc.cry(tb, A0, A1)
    return qc


def select(qc):
    for i, gate in ((1, XGate()), (2, YGate()), (3, ZGate())):
        ctrl = int(format(i, "02b")[::-1], 2)                 # Qiskit reads ctrl_state little-endian
        qc.append(gate.control(2, ctrl_state=ctrl, annotated=True), [A0, A1, S])


def lcu(alphas=common.ALPHAS) -> QuantumCircuit:
    prep = prepare(alphas)
    qc = QuantumCircuit(3)
    qc.compose(prep, inplace=True)
    qc.barrier()
    select(qc)
    qc.barrier()
    qc.compose(prep.inverse(), inplace=True)
    return qc


def block(alphas=common.ALPHAS) -> np.ndarray:
    """lambda x top-left 2x2 block of the LCU unitary: should equal M."""
    U = Operator(lcu(alphas)).reverse_qargs().data
    return common.lam(alphas) * U[:2, :2]


def apply(alphas, theta: float, phi: float):
    qc = QuantumCircuit(3)
    qc.ry(theta, S)
    qc.p(phi, S)
    qc.compose(lcu(alphas), inplace=True)
    return common.postselect(Statevector.from_instruction(qc).reverse_qargs().data)


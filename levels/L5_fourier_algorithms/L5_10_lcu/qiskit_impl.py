"""L5-10 Linear combination of unitaries, LCU (Qiskit).

Apply the non-unitary M = 1.0 I + 0.6 X + 0.3 Y + 0.1 Z to a qubit with three steps on a 2-qubit index register:
  PREPARE  : |00> -> sum_i sqrt(a_i / lambda)|i>    (RY tree, as in L3-10)
  SELECT   : index i applies U_i (I, X, Y, Z) to the system
  UNPREPARE: PREPARE^dagger
If the index register is measured as 00, the system holds M|psi> / ||M|psi>||.
Success probability ||M psi||^2 / lambda^2, lambda = sum a_i.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate, YGate, ZGate
from qiskit.quantum_info import Operator, Statevector

_spec = importlib.util.spec_from_file_location("l5_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
A0, A1, S = 0, 1, 2


def prepare(alphas) -> QuantumCircuit:
    p = np.asarray(alphas, dtype=float) / np.sum(alphas)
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


build_circuit = lcu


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


if __name__ == "__main__":
    print(lcu().draw(fold=-1))
    print("M = 1.0 I + 0.6 X + 0.3 Y + 0.1 Z,  lambda =", common.lam(common.ALPHAS))
    print("lambda x block of the circuit:\n", np.round(block(), 4))
    print("M classically:\n", np.round(common.matrix(common.ALPHAS), 4))
    print("input (theta, phi) | P(index 00) | classical P | fidelity with M psi")
    for t, f in common.INPUTS:
        p, out = apply(common.ALPHAS, t, f)
        pc, vc = common.classical_apply(common.ALPHAS, t, f)
        print(f"({t:+.3f}, {f:+.3f})    | {p:.4f}      | {pc:.4f}      | {common.fidelity(out, vc):.6f}")

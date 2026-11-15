"""L6-04 BUGGY (qiskit): ansatz_not_entangling.

The CNOT is missing, so the ansatz can only make product states and can never reach the entangled
singlet. VQE still runs smoothly: the energy falls, the optimiser converges, and the result obeys the
variational bound E >= E0. It just converges to -1 (the best product state) instead of -3.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ENTANGLERS = []                  # BUG: no entangling gate, so the ansatz only makes product states


def ansatz(t) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(t[0], 0)
    qc.ry(t[1], 1)
    for c, tgt in ENTANGLERS:
        qc.cx(c, tgt)
    qc.ry(t[2], 0)
    qc.ry(t[3], 1)
    return qc


def build_circuit(t=common.START) -> QuantumCircuit:
    return ansatz(t)


def _op(terms) -> SparsePauliOp:
    return SparsePauliOp.from_list([(label[::-1], c) for c, label in terms])


def energy_fn(terms=common.HEISENBERG):
    op = _op(terms)
    return lambda t: float(np.real(Statevector.from_instruction(ansatz(t)).expectation_value(op)))


def state(t) -> np.ndarray:
    return Statevector.from_instruction(ansatz(t)).reverse_qargs().data


def run_vqe(terms=common.HEISENBERG):
    return common.vqe(energy_fn(terms))


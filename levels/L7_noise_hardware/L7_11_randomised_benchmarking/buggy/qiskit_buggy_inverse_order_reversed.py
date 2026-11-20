"""L7-11 BUGGY (qiskit): inverse_order_reversed.

The recovery Clifford is computed from C1 C2 ... Cm instead of Cm ... C1. For one Clifford the order
does not matter, so sequences of length 1 still return to |0>. Longer sequences do not.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, Operator

_spec = importlib.util.spec_from_file_location("l7_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def clifford_circuit(i: int) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for g in common.CLIFFORDS[i]:
        getattr(qc, g)(0)
    return qc


def recovery(seq) -> int:
    total = Operator(np.eye(2))
    for i in seq:
        total = total @ Operator(clifford_circuit(i))          # BUG: product in the wrong order
    return common.index_of(total.adjoint().data)


def full_sequence(seq) -> list:
    return list(seq) + [recovery(seq)]


def build_circuit(seq=None) -> QuantumCircuit:
    seq = common.random_sequence(5, 0) if seq is None else seq
    qc = QuantumCircuit(1)
    for i in full_sequence(seq):
        qc.compose(clifford_circuit(i), inplace=True)
        qc.barrier()
    return qc


def survival(seq, lam=common.LAM) -> float:
    noise = Kraus(common.depol_kraus(lam))
    rho = DensityMatrix.from_label("0")
    for i in full_sequence(seq):
        rho = rho.evolve(clifford_circuit(i))
        if lam:
            rho = rho.evolve(noise)
    return float(np.real(rho.data[0, 0]))


def rb_curve(lam=common.LAM) -> dict:
    return {m: float(np.mean([survival(common.random_sequence(m, s), lam) for s in common.SEEDS])) for m in common.LENGTHS}


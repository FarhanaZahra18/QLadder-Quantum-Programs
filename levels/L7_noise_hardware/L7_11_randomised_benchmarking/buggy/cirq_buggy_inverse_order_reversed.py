"""L7-11 BUGGY (cirq): inverse_order_reversed.

The recovery Clifford is computed from C1 C2 ... Cm instead of Cm ... C1. For one Clifford the order
does not matter, so sequences of length 1 still return to |0>. Longer sequences do not.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)
GATE = {"h": cirq.H, "s": cirq.S}


def clifford_ops(i: int) -> list:
    return [GATE[g](Q) for g in common.CLIFFORDS[i]]


def clifford_matrix(i: int) -> np.ndarray:
    return cirq.unitary(cirq.Circuit(clifford_ops(i))) if common.CLIFFORDS[i] else np.eye(2)


def recovery(seq) -> int:
    total = np.eye(2)
    for i in seq:
        total = total @ clifford_matrix(i)                      # BUG: product in the wrong order
    return common.index_of(total.conj().T)


def full_sequence(seq) -> list:
    return list(seq) + [recovery(seq)]


def survival(seq, lam=common.LAM) -> float:
    ops = []
    for i in full_sequence(seq):
        ops += clifford_ops(i)
        if lam:
            ops.append(cirq.KrausChannel(common.depol_kraus(lam), validate=True).on(Q))
    circuit = cirq.Circuit(ops) if ops else cirq.Circuit(cirq.I(Q))
    rho = SIM.simulate(circuit, qubit_order=[Q]).final_density_matrix
    return float(np.real(rho[0, 0]))


def rb_curve(lam=common.LAM) -> dict:
    return {m: float(np.mean([survival(common.random_sequence(m, s), lam) for s in common.SEEDS])) for m in common.LENGTHS}


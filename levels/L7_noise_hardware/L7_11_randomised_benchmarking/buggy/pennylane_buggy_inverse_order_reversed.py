"""L7-11 BUGGY (pennylane): inverse_order_reversed.

The recovery Clifford is computed from C1 C2 ... Cm instead of Cm ... C1. For one Clifford the order
does not matter, so sequences of length 1 still return to |0>. Longer sequences do not.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=1)
GATE = {"h": qml.Hadamard, "s": qml.S}


def apply_clifford(i: int):
    for g in common.CLIFFORDS[i]:
        GATE[g](wires=0)


def clifford_matrix(i: int) -> np.ndarray:
    return qml.matrix(apply_clifford, wire_order=[0])(i) if common.CLIFFORDS[i] else np.eye(2)


def recovery(seq) -> int:
    total = np.eye(2)
    for i in seq:
        total = total @ clifford_matrix(i)                      # BUG: product in the wrong order
    return common.index_of(total.conj().T)


def full_sequence(seq) -> list:
    return list(seq) + [recovery(seq)]


@qml.qnode(dev)
def _run(full, lam):
    for i in full:
        apply_clifford(i)
        if lam:
            qml.QubitChannel(common.depol_kraus(lam), wires=0)
    return qml.probs(wires=0)


def survival(seq, lam=common.LAM) -> float:
    return float(_run(full_sequence(seq), lam)[0])


def rb_curve(lam=common.LAM) -> dict:
    return {m: float(np.mean([survival(common.random_sequence(m, s), lam) for s in common.SEEDS])) for m in common.LENGTHS}


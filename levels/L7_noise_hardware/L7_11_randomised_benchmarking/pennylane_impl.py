"""L7-11 Randomised benchmarking (PennyLane). Same Cliffords, sequences and noise as qiskit_impl.py,
simulated on default.mixed with qml.QubitChannel after every Clifford. Recovery from qml.matrix.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_11_common", Path(__file__).parent / "common.py")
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
        total = clifford_matrix(i) @ total                      # later Cliffords act after earlier ones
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


if __name__ == "__main__":
    print("noise-free survival, m = 100:", round(survival(common.random_sequence(100, 0), 0.0), 6))
    curve = rb_curve()
    for m, p in curve.items():
        print(f"m = {m:3}: P(0) = {p:.5f}  (model {common.survival_model(m):.5f})")
    A, p, B = common.fit_decay(list(curve), list(curve.values()))
    print(f"fit: p = {p:.4f} -> error per Clifford r = {common.error_per_clifford(p):.4f}")

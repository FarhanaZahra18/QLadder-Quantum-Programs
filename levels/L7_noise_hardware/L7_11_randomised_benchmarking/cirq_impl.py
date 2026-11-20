"""L7-11 Randomised benchmarking (Cirq). Same Cliffords, sequences and noise as qiskit_impl.py,
simulated with cirq.DensityMatrixSimulator and cirq.KrausChannel after every Clifford.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_11_common", Path(__file__).parent / "common.py")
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
        total = clifford_matrix(i) @ total                      # later Cliffords act after earlier ones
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


if __name__ == "__main__":
    print("noise-free survival, m = 100:", round(survival(common.random_sequence(100, 0), 0.0), 6))
    curve = rb_curve()
    for m, p in curve.items():
        print(f"m = {m:3}: P(0) = {p:.5f}  (model {common.survival_model(m):.5f})")
    A, p, B = common.fit_decay(list(curve), list(curve.values()))
    print(f"fit: p = {p:.4f} -> error per Clifford r = {common.error_per_clifford(p):.4f}")

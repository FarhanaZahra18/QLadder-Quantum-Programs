"""L7-11 Randomised benchmarking (Qiskit).

Random sequences of the 24 one-qubit Cliffords (written with H and S), each followed by the recovery
Clifford that undoes the whole sequence. Simulated with DensityMatrix and a depolarising Kraus channel
after every Clifford. Fitting P(0) = A p^m + B gives the average error per Clifford r = (1 - p) / 2.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, Operator

_spec = importlib.util.spec_from_file_location("l7_11_common", Path(__file__).parent / "common.py")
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
        total = Operator(clifford_circuit(i)) @ total          # later Cliffords act after earlier ones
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


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    print("noise-free survival, m = 100:", round(survival(common.random_sequence(100, 0), 0.0), 6))
    curve = rb_curve()
    print("m   | P(0) simulated | model 1/2 + 1/2 (1 - LAM)^(m+1)")
    for m, p in curve.items():
        print(f"{m:3} | {p:.5f}        | {common.survival_model(m):.5f}")
    A, p, B = common.fit_decay(list(curve), list(curve.values()))
    print(f"fit: A = {A:.3f}, p = {p:.4f}, B = {B:.3f} -> error per Clifford r = {common.error_per_clifford(p):.4f} "
          f"(set: LAM/2 = {common.LAM / 2})")

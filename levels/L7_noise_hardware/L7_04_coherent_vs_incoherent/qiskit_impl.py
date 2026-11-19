"""L7-04 Coherent vs incoherent errors (Qiskit).

Same single-gate error size, very different behaviour over many gates:
a systematic over-rotation RX(eps) (coherent) versus a random bit flip with p = sin^2(eps/2) (incoherent).
Simulated with DensityMatrix so both kinds can be compared on equal terms.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RXGate, XGate
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l7_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
BIT_FLIP = Kraus([np.sqrt(1 - common.P) * np.eye(2), np.sqrt(common.P) * np.array([[0, 1], [1, 0]])])


def coherent_error(rho: DensityMatrix) -> DensityMatrix:
    return rho.evolve(RXGate(common.EPS))


def incoherent_error(rho: DensityMatrix) -> DensityMatrix:
    return rho.evolve(BIT_FLIP)


def run(kind: str, n: int) -> np.ndarray:
    error = coherent_error if kind == "coherent" else incoherent_error
    rho = DensityMatrix.from_label("0")
    for _ in range(n):
        rho = error(rho.evolve(XGate()))
    return rho.data


def build_circuit():
    qc = QuantumCircuit(1)
    for _ in range(4):
        qc.x(0)
        qc.rx(common.EPS, 0)
    return qc


def table():
    return {kind: {n: common.infidelity(run(kind, n), n) for n in common.NS} for kind in ("coherent", "incoherent")}


if __name__ == "__main__":
    print(build_circuit().draw())
    print(f"p = {common.P}, eps = {common.EPS:.4f} rad (same one-gate error)")
    t = table()
    print("N  | coherent 1-F | purity | incoherent 1-F | purity")
    for n in common.NS:
        print(f"{n:2} | {t['coherent'][n]:.4f}       | {common.purity(run('coherent', n)):.3f}  | "
              f"{t['incoherent'][n]:.4f}         | {common.purity(run('incoherent', n)):.3f}")
    for kind in t:
        print(f"{kind}: growth exponent {common.growth_exponent(t[kind]):.2f} -> classified as {common.classify(t[kind])}")

"""L7-04 BUGGY (qiskit): coherent_error_labelled_random.

The systematic over-rotation RX(eps) is modelled as a random bit flip with the same one-gate error
p = sin^2(eps/2). After one gate the two are indistinguishable, but over many gates the "coherent" error now
grows linearly, lowers the purity, and is classified as incoherent.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RXGate, XGate
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l7_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
BIT_FLIP = Kraus([np.sqrt(1 - common.P) * np.eye(2), np.sqrt(common.P) * np.array([[0, 1], [1, 0]])])


def coherent_error(rho: DensityMatrix) -> DensityMatrix:
    return rho.evolve(Kraus([np.cos(common.EPS / 2) * np.eye(2), np.sin(common.EPS / 2) * np.array([[0, 1], [1, 0]])]))   # BUG: over-rotation modelled as a random flip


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


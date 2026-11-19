"""L7-01 BUGGY (qiskit): trace_not_one.

The mixture uses the weight p for both states, so Tr(rho) = 2p instead of 1. With p = 0.5, the case
most people try first, the two are identical. Pure and reduced states are not affected.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, partial_trace

_spec = importlib.util.spec_from_file_location("l7_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def prep(theta, phi) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.ry(theta, 0)
    qc.p(phi, 0)
    return qc


def build_circuit():
    qc = QuantumCircuit(2)
    qc.ry(np.pi / 3, 0)
    qc.cx(0, 1)
    return qc


def pure(theta, phi) -> np.ndarray:
    return DensityMatrix.from_instruction(prep(theta, phi)).data


def mixture(p, a, b) -> np.ndarray:
    rho_a, rho_b = pure(*a), pure(*b)
    return p * rho_a + p * rho_b            # BUG: second weight should be (1 - p), so Tr(rho) = 2p


def reduced(theta) -> np.ndarray:
    qc = QuantumCircuit(2)
    qc.ry(theta, 0)
    qc.cx(0, 1)
    return partial_trace(DensityMatrix.from_instruction(qc), [1]).data       # trace out q1, keep q0


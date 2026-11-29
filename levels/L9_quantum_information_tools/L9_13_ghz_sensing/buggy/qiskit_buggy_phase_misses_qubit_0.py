"""L9-13 BUGGY (qiskit): phase_misses_qubit_0.

The phase loop starts at qubit 1, so only N - 1 qubits sense the field. GHZ still beats the product probe and
all states stay valid, but the Fisher information is (N - 1)^2 instead of N^2, and for N = 1 nothing is sensed.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l9_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def encode(qc: QuantumCircuit, n: int, phi: float):
    for q in range(1, n):                                         # BUG: q0 gets no phase
        qc.rz(phi, q)


def ghz_probe(n, phi) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    qc.h(0)
    for q in range(n - 1):
        qc.cx(q, q + 1)
    encode(qc, n, phi)
    return qc


def product_probe(n, phi) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    qc.h(range(n))
    encode(qc, n, phi)
    return qc


def build_circuit(n=4, phi=common.PHI) -> QuantumCircuit:
    qc = ghz_probe(n, phi)
    for q in reversed(range(n - 1)):
        qc.cx(q, q + 1)
    qc.h(0)
    qc.measure_all()
    return qc


def state(kind, n, phi) -> np.ndarray:
    qc = ghz_probe(n, phi) if kind == "ghz" else product_probe(n, phi)
    return Statevector(qc.reverse_bits()).data


def readout_probs(kind, n, phi) -> np.ndarray:
    """GHZ: P(q0 = 0, 1) after decoding. Product: all 2^n outcomes after H on every qubit."""
    if kind == "ghz":
        qc = ghz_probe(n, phi)
        for q in reversed(range(n - 1)):
            qc.cx(q, q + 1)
        qc.h(0)
        return Statevector(qc).probabilities([0])
    qc = product_probe(n, phi)
    qc.h(range(n))
    return Statevector(qc.reverse_bits()).probabilities()


def fisher(kind, n, phi=common.PHI):
    return (common.qfi(lambda p: state(kind, n, p), phi), common.cfi(lambda p: readout_probs(kind, n, p), phi))

"""L3-09 BUGGY (qiskit): last_feature_dropped.

Angle encoding skips the last feature (off-by-one), so that qubit stays |0>.
Data whose last value is 0 hides the bug. Basis and amplitude encoding are correct.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import StatePreparation
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l3_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def basis_circuit(bits: str) -> QuantumCircuit:
    qc = QuantumCircuit(len(bits))
    for i, b in enumerate(bits):
        if b == "1":
            qc.x(i)
    return qc


def angle_circuit(x, x_max: float = 1.0) -> QuantumCircuit:
    a = common.angles(x, x_max)
    qc = QuantumCircuit(len(a))
    for i in range(len(a) - 1):  # BUG: off-by-one, last feature never encoded
        qc.ry(a[i], i)
    return qc


def amplitude_circuit(x) -> QuantumCircuit:
    v = common.amplitude_ref(x)                       # pad to a power of 2 and normalise
    n = int(np.log2(len(v)))
    qc = QuantumCircuit(n)
    qc.append(StatePreparation(v), list(reversed(range(n))))   # reversed: Qiskit is little-endian
    return qc


def _sv(qc):
    return Statevector.from_instruction(qc).reverse_qargs().data


def basis_state(bits):
    return _sv(basis_circuit(bits))


def angle_state(x, x_max=1.0):
    return _sv(angle_circuit(x, x_max))


def amplitude_state(x):
    return _sv(amplitude_circuit(x))


def build_circuit() -> QuantumCircuit:
    return angle_circuit([0.2, 0.5, 0.9])

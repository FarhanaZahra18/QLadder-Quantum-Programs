"""L10-03 BUGGY (qiskit): global_phase_not_ignored.

The checker compares the two unitaries entry by entry. Circuits that are equal exactly pass, different ones fail,
but equivalent circuits that differ by a global phase (RZ vs P, Y vs Z X) are wrongly called different.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l10_03_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def equivalent(u: np.ndarray, v: np.ndarray, atol=1e-9) -> bool:
    """True if v = e^(i a) u for some a."""
    return bool(np.allclose(u, v, atol=atol))                     # BUG: global phase not ignored


def global_phase(u, v) -> float:
    return float(np.angle(np.trace(u.conj().T @ v)))


def build_circuit(ops=None) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    for op in common.TOFFOLI if ops is None else ops:
        getattr(qc, op[0])(*op[1:])
    return qc


def unitary(ops) -> np.ndarray:
    return Operator(build_circuit(ops).reverse_bits()).data       # q0-first


def library_equiv(ops_a, ops_b) -> bool:
    return bool(Operator(build_circuit(ops_a)).equiv(Operator(build_circuit(ops_b))))


def check(name) -> bool:
    a, b, _, _ = common.PAIRS[name]
    return equivalent(unitary(a), unitary(b))

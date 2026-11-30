"""L10-04 BUGGY (qiskit): phase_sign_flipped.

The program applies RZ(-phi) instead of RZ(phi), so the relative phase is -phi. Norm, ZZ, probabilities and
<XX> (cos is even) are unchanged, and the round trip uses the same wrong circuit, so it returns |00> anyway.
Only a property that pins the full state (or an odd function of phi such as <XY>) catches it.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l10_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(theta=1.1, phi=0.7) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(theta, 0)
    qc.cx(0, 1)
    qc.rz(-phi, 1)                                                # BUG: sign of phi
    return qc


def state(theta, phi) -> np.ndarray:
    return Statevector(build_circuit(theta, phi).reverse_bits()).data   # q0-first


def round_trip(theta, phi) -> np.ndarray:
    qc = build_circuit(theta, phi)
    return Statevector(qc.compose(qc.inverse()).reverse_bits()).data


def check(prop, theta, phi) -> bool:
    return common.holds(prop, state(theta, phi), theta, phi, round_trip(theta, phi))

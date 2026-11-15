"""L3-11 BUGGY (qiskit): parameters_swapped.

The values for theta and phi are bound to the wrong parameters. <Z> = cos(theta) cos(phi)
is symmetric, so <Z> and its gradient look perfect; only an asymmetric observable (<X>) shows it.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l3_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

THETA, PHI = Parameter("theta"), Parameter("phi")


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.rx(PHI, 0)
    qc.ry(THETA, 0)
    return qc


TEMPLATE = build_circuit()


def bind(theta: float, phi: float) -> QuantumCircuit:
    return TEMPLATE.assign_parameters([theta, phi])  # BUG: a list binds in Qiskit's alphabetical order (phi, theta)


def expectations(theta: float, phi: float) -> tuple[float, float]:
    sv = Statevector.from_instruction(bind(theta, phi))
    return (float(sv.expectation_value(SparsePauliOp("Z")).real),
            float(sv.expectation_value(SparsePauliOp("X")).real))


def exp_z(theta, phi):
    return expectations(theta, phi)[0]


def gradient(theta: float, phi: float):
    return common.parameter_shift(exp_z, theta, phi)

"""L6-07 BUGGY (qiskit): metric_not_regularised.

The QNG step solves g x = grad with no regularisation. From a generic start g is invertible and QNG works
(a little slower early on). But where the metric is singular, here at t0 = t1 = 0 where RZ(t2), RZ(t3) do nothing,
the solve fails or returns huge steps.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
H = SparsePauliOp.from_list([(p[::-1], c) for c, p in common.TERMS])


def ansatz(t) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(t[0], 0)
    qc.ry(t[1], 1)
    qc.cx(0, 1)
    qc.rz(t[2], 0)
    qc.rz(t[3], 1)
    return qc


def build_circuit(t=common.START) -> QuantumCircuit:
    return ansatz(t)


def state(t) -> np.ndarray:
    return Statevector.from_instruction(ansatz(t)).reverse_qargs().data


def energy(t) -> float:
    return float(np.real(Statevector.from_instruction(ansatz(t)).expectation_value(H)))


def metric(t) -> np.ndarray:
    return common.metric_from_states(state, t)


def gradient(t) -> np.ndarray:
    return common.param_shift(energy, t)


def qng_direction(t) -> np.ndarray:
    return np.linalg.solve(metric(t), gradient(t))                 # BUG: metric not regularised (no + lam I)


def run(method: str = "qng", start=common.START):
    direction = qng_direction if method == "qng" else gradient
    return common.descend(energy, direction, start)


"""L3-10 BUGGY (qiskit): signs_dropped.

The angle tree is built from |v| instead of v, so every amplitude comes out POSITIVE.
Probabilities are still exactly right, and non-negative targets are prepared perfectly.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l3_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(v=(3, -1, 2, -5)) -> QuantumCircuit:
    levels = common.tree_angles(np.abs(v))  # BUG: signs dropped; tree built from |amplitudes|
    n = len(levels)
    qc = QuantumCircuit(n)
    for k, level in enumerate(levels):
        for prefix, theta in level.items():
            if k == 0:
                qc.ry(theta, 0)
            else:
                qc.append(RYGate(theta).control(k, ctrl_state=prefix[::-1], annotated=True), list(range(k)) + [k])
    return qc


def prepared_state(v):
    return Statevector.from_instruction(build_circuit(v)).reverse_qargs().data

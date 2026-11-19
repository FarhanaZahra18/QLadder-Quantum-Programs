"""L7-05 BUGGY (qiskit): flip_probs_swapped.

The readout model swaps the two flip probabilities: 0 -> 1 happens with 8 % and 1 -> 0 with 2 %, the
opposite of the device spec. The channel is still valid, and calibration-based mitigation still recovers the
ideal distributions perfectly, because it measures whatever noise is really there. With equal flip
probabilities the swap has no effect at all.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l7_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def readout_kraus(p01=common.P01, p10=common.P10):
    return [np.diag([np.sqrt(1 - p10), np.sqrt(1 - p01)]),            # (and the no-flip part to match)
            np.array([[0, np.sqrt(p01)], [0, 0]]),            # BUG: flip probabilities swapped
            np.array([[0, 0], [np.sqrt(p10), 0]])]            # BUG: (1 -> 0 uses P01, 0 -> 1 uses P10)


def prepare(name: str) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if name == "bell":
        qc.h(0)
        qc.cx(0, 1)
    elif name == "ry":
        qc.ry(1.2, 0)
        qc.ry(0.8, 1)
    else:                                                      # a basis state such as "01"
        for q, b in enumerate(name):
            if b == "1":
                qc.x(q)
    return qc


def build_circuit():
    return prepare("bell")


def measured_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    """Probabilities that a noisy readout reports (q0-first order)."""
    rho = DensityMatrix.from_instruction(prepare(name))
    k = Kraus(readout_kraus(p01, p10))
    rho = rho.evolve(k, qargs=[0]).evolve(k, qargs=[1])
    return rho.reverse_qargs().probabilities()


def ideal_probs(name: str) -> np.ndarray:
    return DensityMatrix.from_instruction(prepare(name)).reverse_qargs().probabilities()


def calibration_matrix(p01=common.P01, p10=common.P10) -> np.ndarray:
    return np.column_stack([measured_probs(b, p01, p10) for b in common.BASIS])


def mitigated_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    return common.mitigate(calibration_matrix(p01, p10), measured_probs(name, p01, p10))


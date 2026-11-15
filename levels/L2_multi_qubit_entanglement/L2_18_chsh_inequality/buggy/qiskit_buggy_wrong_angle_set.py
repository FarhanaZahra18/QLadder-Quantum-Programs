"""BUGGY VARIANT of L2-18 (Qiskit).

Bug: wrong angle set: Bob's second angle has the wrong sign (-pi/4 instead of 3pi/4).
The four terms cancel and S = 0: the "test" finds no violation even though the state is maximally entangled.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l2_18_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(alice_angle: float = 0.0, bob_angle: float = np.pi / 4) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)              # |Phi+>
    qc.ry(-alice_angle, 0)   # measurement directions rotated onto Z
    qc.ry(-bob_angle, 1)
    return qc


def correlation(a: float, b: float) -> float:
    """Exact E(a, b) from the statevector."""
    return float(Statevector.from_instruction(build_circuit(a, b)).expectation_value(SparsePauliOp("ZZ")).real)


def sampled_correlation(a: float, b: float, shots: int = 2000, seed: int | None = 42) -> float:
    qc = build_circuit(a, b)
    qc.measure_all()
    counts = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    same = counts.get("00", 0) + counts.get("11", 0)
    return (2 * same - shots) / shots   # P(same) - P(different)


BAD_ANGLES = {**common.OPTIMAL, "b2": -common.np.pi / 4}  # BUG: should be 3pi/4


def S(angles: dict = BAD_ANGLES, sampled: bool = False) -> float:
    return common.chsh(sampled_correlation if sampled else correlation, angles)


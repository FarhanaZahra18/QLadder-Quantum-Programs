"""L10-02 BUGGY (qiskit): wrong_degrees_of_freedom.

The degrees of freedom are the number of outcomes instead of that number minus 1. Every p-value comes out too
large: correct programs still pass (even more often) and grossly wrong ones still fail, but the false-alarm rate
is below ALPHA and small errors are missed more often.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from scipy.stats import chi2

_spec = importlib.util.spec_from_file_location("l10_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def chi_square_test(counts: dict, probs: dict, shots: int):
    """(statistic, degrees of freedom, p-value)."""
    keep = [o for o in common.OUTCOMES if probs.get(o, 0) > 0]
    if any(counts.get(o, 0) for o in common.OUTCOMES if o not in keep):
        return float("inf"), len(keep) - 1, 0.0
    stat = sum((counts.get(o, 0) - shots * probs[o]) ** 2 / (shots * probs[o]) for o in keep)
    dof = len(keep)                                               # BUG: forgets the - 1
    return float(stat), dof, float(chi2.sf(stat, dof))


def build_circuit(variant="correct") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.VARIANTS[variant]:
        getattr(qc, op[0])(*op[1:])
    qc.measure_all()
    return qc


def counts(variant, shots=common.SHOTS, seed=0) -> dict:
    qc = build_circuit(variant)
    qc.remove_final_measurements()
    sv = Statevector(qc)
    sv.seed(seed)
    return {k[::-1]: int(v) for k, v in sv.sample_counts(shots).items()}   # Qiskit keys are q1 q0


def p_values(variant, reference="correct", seeds=common.SEEDS, shots=common.SHOTS) -> np.ndarray:
    probs = common.expected_probs(reference)
    return np.array([chi_square_test(counts(variant, shots, s), probs, shots)[2] for s in seeds])

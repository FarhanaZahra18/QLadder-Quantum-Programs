"""L10-02 Statistical test on counts (Qiskit).

Chi-square goodness-of-fit (scipy.stats.chi2, a Qiskit dependency) of seeded Statevector.sample_counts against
the expected probabilities of the correct program: false-alarm rate on the correct program, power on wrong ones.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from scipy.stats import chi2

_spec = importlib.util.spec_from_file_location("l10_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def chi_square_test(counts: dict, probs: dict, shots: int):
    """(statistic, degrees of freedom, p-value)."""
    keep = [o for o in common.OUTCOMES if probs.get(o, 0) > 0]
    if any(counts.get(o, 0) for o in common.OUTCOMES if o not in keep):
        return float("inf"), len(keep) - 1, 0.0
    stat = sum((counts.get(o, 0) - shots * probs[o]) ** 2 / (shots * probs[o]) for o in keep)
    dof = len(keep) - 1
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


if __name__ == "__main__":
    print(build_circuit().draw())
    probs = common.expected_probs("correct")
    print("expected probabilities:", {o: round(p, 4) for o, p in probs.items()})
    c = counts("correct")
    stat, dof, p = chi_square_test(c, probs, common.SHOTS)
    print(f"seed 0 counts {c}: chi2 = {stat:.3f}, dof = {dof}, p = {p:.3f}")
    print(f"{'program':<13} {'rejected (p < ' + str(common.ALPHA) + ')':>20} {'mean p':>7}   over {len(common.SEEDS)} seeds")
    for v in ("correct", "slightly_off", "missing_cx"):
        ps = p_values(v)
        print(f"{v:<13} {np.mean(ps < common.ALPHA):20.3f} {ps.mean():7.3f}")

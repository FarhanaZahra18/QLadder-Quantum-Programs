"""L10-01 BUGGY (qiskit): exact_counts_assertion.

The counts check demands counts == round(shots * p) for every outcome. That only holds when the outcome is
certain; for any superposition the correct program fails the test almost every time (a false alarm), while
broken programs are still rejected - so the test looks strict but cannot pass.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l10_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


# --- the assertions -----------------------------------------------------------------------------------
def states_equal(actual, expected, atol=1e-9) -> bool:
    """Equal up to a global phase."""
    return bool(abs(abs(np.vdot(expected, actual)) - 1) < atol and abs(np.vdot(actual, actual) - 1) < atol)


def probabilities_equal(actual: dict, expected: dict, atol=1e-9) -> bool:
    return all(abs(actual.get(o, 0) - expected.get(o, 0)) < atol for o in common.OUTCOMES)


def counts_consistent(counts: dict, expected: dict, shots: int) -> bool:
    """Every outcome within Z_LIMIT standard deviations; impossible outcomes must not appear."""
    for o in common.OUTCOMES:
        p, c = expected.get(o, 0.0), counts.get(o, 0)
        if p == 0:
            if c:
                return False
            continue
        if c != round(shots * p):                                 # BUG: sampled counts compared exactly
            return False
    return True


# --- the program under test ---------------------------------------------------------------------------
def build_circuit(variant="correct") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.VARIANTS[variant]:
        getattr(qc, op[0])(*op[1:])
    return qc


def state(variant) -> np.ndarray:
    return Statevector(build_circuit(variant).reverse_bits()).data   # q0-first


def counts(variant, shots=common.SHOTS, seed=0) -> dict:
    sv = Statevector(build_circuit(variant))
    sv.seed(seed)
    raw = sv.sample_counts(shots)
    return {k[::-1]: int(v) for k, v in raw.items()}                # Qiskit keys are q1 q0

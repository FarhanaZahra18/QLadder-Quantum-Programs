"""L10-01 Statevector assertions (Qiskit).

Assertion helpers for exact (Statevector) and sampled (Statevector.sample_counts with a seed) results,
applied to the correct program and to broken variants. Counts are converted to q0-first keys.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l10_01_common", Path(__file__).parent / "common.py")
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
        if abs(c - shots * p) > common.Z_LIMIT * np.sqrt(shots * p * (1 - p)):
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


if __name__ == "__main__":
    print(build_circuit().draw())
    expected = common.EXPECTED_STATE["correct"]
    exp_p = common.probabilities(expected)
    print(f"{'variant':<15} {'state ok':>8} {'probs ok':>8} {'counts ok (seed 0)':>18}  counts")
    for v in ("correct", "global_phase", "relative_phase", "missing_cx"):
        c = counts(v)
        print(f"{v:<15} {str(states_equal(state(v), expected)):>8} "
              f"{str(probabilities_equal(common.probabilities(state(v)), exp_p)):>8} "
              f"{str(counts_consistent(c, exp_p, common.SHOTS)):>18}  {dict(sorted(c.items()))}")
    ok = sum(counts_consistent(counts("correct", seed=s), exp_p, common.SHOTS) for s in common.SEEDS)
    print(f"correct program accepted for {ok} of {len(common.SEEDS)} seeds; "
          f"expected counts {({o: round(p * common.SHOTS, 1) for o, p in exp_p.items() if p})}")

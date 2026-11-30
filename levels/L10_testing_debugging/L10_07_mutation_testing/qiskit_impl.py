"""L10-07 Mutation testing demo (Qiskit).

Mutants of the program in common.py; Operator for the equivalence check, Statevector for the state suite and
seeded Statevector.sample_counts with a chi-square test (scipy) for the counts suite.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator, Statevector
from scipy.stats import chi2

_spec = importlib.util.spec_from_file_location("l10_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(ops=None) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    for op in common.PROGRAM if ops is None else ops:
        getattr(qc, op[0])(*op[1:])
    return qc


def unitary(ops) -> np.ndarray:
    return Operator(build_circuit(ops).reverse_bits()).data


def state(ops) -> np.ndarray:
    return Statevector(build_circuit(ops).reverse_bits()).data


def counts(ops, shots=common.SHOTS, seed=common.SEED) -> dict:
    sv = Statevector(build_circuit(ops))
    sv.seed(seed)
    return {k[::-1]: int(v) for k, v in sv.sample_counts(shots).items()}


# --- the two test suites and the bookkeeping ----------------------------------------------------------
def equivalent(ops_a, ops_b) -> bool:
    u, v = unitary(ops_a), unitary(ops_b)
    return bool(abs(abs(np.trace(u.conj().T @ v)) - u.shape[0]) < 1e-9)


def counts_suite_passes(ops) -> bool:
    probs = np.abs(state(common.PROGRAM)) ** 2
    c = counts(ops)
    keep = probs > 1e-12
    if any(c.get(o, 0) for o, k in zip(common.OUTCOMES, keep) if not k):
        return False
    e = common.SHOTS * probs[keep]
    o = np.array([c.get(k, 0) for k, kk in zip(common.OUTCOMES, keep) if kk])
    return bool(chi2.sf(np.sum((o - e) ** 2 / e), int(keep.sum()) - 1) >= common.ALPHA)


def state_suite_passes(ops) -> bool:
    return bool(abs(abs(np.vdot(state(common.PROGRAM), state(ops))) - 1) < 1e-9)


def report() -> list:
    """[(mutant name, equivalent?, killed by counts suite?, killed by state suite?)]"""
    return [(name, equivalent(common.PROGRAM, m), not counts_suite_passes(m), not state_suite_passes(m))
            for name, m in common.mutants()]


def mutation_score(rows, suite: str) -> float:
    col = 2 if suite == "counts" else 3
    killed = sum(r[col] for r in rows)
    return killed / (len(rows) - sum(r[1] for r in rows))           # equivalent mutants cannot be killed


if __name__ == "__main__":
    print(build_circuit().draw())
    rows = report()
    print(f"{'mutant':<18} {'equivalent':>10} {'killed by counts':>17} {'killed by state':>16}")
    for name, eq, kc, ks in rows:
        print(f"{name:<18} {str(eq):>10} {str(kc):>17} {str(ks):>16}")
    n_eq = sum(r[1] for r in rows)
    print(f"{len(rows)} mutants, {n_eq} equivalent")
    for suite in ("counts", "state"):
        print(f"mutation score, {suite} suite: {mutation_score(rows, suite):.3f}")

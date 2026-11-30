"""L10-07 Mutation testing demo (Cirq).

Same mutants, suites and score as qiskit_impl.py: cirq.unitary for the equivalence check, cirq.Simulator for the
state suite and seeded cirq.Simulator.run for the counts suite.
"""
import importlib.util
from collections import Counter
from pathlib import Path

import cirq
import numpy as np
from scipy.stats import chi2

_spec = importlib.util.spec_from_file_location("l10_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)
ONE = {"h": cirq.H, "x": cirq.X, "t": cirq.T, "s": cirq.S, "tdg": cirq.T ** -1}


def _op(op):
    k = op[0]
    if k in ONE:
        return ONE[k](Q[op[1]])
    if k == "ry":
        return cirq.ry(op[1]).on(Q[op[2]])
    if k == "rz":
        return cirq.rz(op[1]).on(Q[op[2]])
    if k == "p":
        return cirq.ZPowGate(exponent=op[1] / np.pi).on(Q[op[2]])
    if k == "cx":
        return cirq.CNOT(Q[op[1]], Q[op[2]])
    return cirq.CZ(Q[op[1]], Q[op[2]])


def build_circuit(ops=None) -> cirq.Circuit:
    return cirq.Circuit(cirq.I.on_each(*Q)) + cirq.Circuit(_op(o) for o in (common.PROGRAM if ops is None else ops))


def unitary(ops) -> np.ndarray:
    return cirq.unitary(build_circuit(ops))


def state(ops) -> np.ndarray:
    return cirq.Simulator(dtype=np.complex128).simulate(build_circuit(ops), qubit_order=Q).final_state_vector


def counts(ops, shots=common.SHOTS, seed=common.SEED) -> dict:
    c = build_circuit(ops) + cirq.measure(*Q, key="m")
    bits = cirq.Simulator(seed=seed).run(c, repetitions=shots).measurements["m"]
    return dict(Counter("".join(str(b) for b in row) for row in bits))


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
    rows = report()
    for name, eq, kc, ks in rows:
        print(f"{name:<18} equivalent {eq!s:<5} counts kills {kc!s:<5} state kills {ks}")
    print(f"score: counts {mutation_score(rows, 'counts'):.3f}, state {mutation_score(rows, 'state'):.3f}")

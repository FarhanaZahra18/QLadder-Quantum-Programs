"""L10-07 Mutation testing demo (PennyLane).

Same mutants, suites and score as qiskit_impl.py: qml.matrix for the equivalence check, qml.state for the state
suite, qml.counts on a seeded device for the counts suite.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml
from scipy.stats import chi2

_spec = importlib.util.spec_from_file_location("l10_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ONE = {"h": qml.Hadamard, "x": qml.PauliX, "t": qml.T, "s": qml.S}
ROT = {"ry": qml.RY, "rz": qml.RZ, "p": qml.PhaseShift}


def _apply(ops):
    for op in ops:
        k = op[0]
        if k in ONE:
            ONE[k](wires=op[1])
        elif k == "tdg":
            qml.adjoint(qml.T(wires=op[1]))
        elif k in ROT:
            ROT[k](op[1], wires=op[2])
        elif k == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        else:
            qml.CZ(wires=[op[1], op[2]])


@qml.qnode(qml.device("default.qubit", wires=common.N))
def _state(ops):
    _apply(ops)
    return qml.state()


def unitary(ops) -> np.ndarray:
    return np.asarray(qml.matrix(_apply, wire_order=list(range(common.N)))(ops))


def state(ops) -> np.ndarray:
    return np.asarray(_state(ops))


def counts(ops, shots=common.SHOTS, seed=common.SEED) -> dict:
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=common.N, seed=seed))
    def run():
        _apply(ops)
        return qml.counts(wires=list(range(common.N)))
    return {str(k): int(v) for k, v in run().items()}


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

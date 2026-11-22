"""L9-04 BUGGY (cirq): y_rotation_missing_sdg.

The Y-basis rotation forgets S^dagger before H, so a qubit "measured in Y" is really measured in X. The
recipes still say Y, so every observable with a Y is estimated from X data.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N_QUBITS)
SIM = cirq.Simulator(dtype=np.complex128)
PAULI = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def _prepare(name):
    ops = []
    for op in common.STATES[name]:
        if op[0] == "h":
            ops.append(cirq.H(Q[op[1]]))
        elif op[0] == "cx":
            ops.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
        elif op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[op[2]]))
        else:
            ops.append(cirq.rx(op[1]).on(Q[op[2]]))
    return ops


def _rotation(setting):
    ops = []
    for q, b in enumerate(setting):
        if b == "X":
            ops.append(cirq.H(Q[q]))
        elif b == "Y":
            ops += [cirq.H(Q[q])]                                 # BUG: S**-1 missing, measures X
    return ops


def _psi(ops):
    return SIM.simulate(cirq.Circuit(ops), qubit_order=Q).final_state_vector


@lru_cache(maxsize=None)
def setting_probs(name) -> dict:
    return {s: np.abs(_psi(_prepare(name) + _rotation(s))) ** 2 for s in common.SETTINGS}


def exact(name, label) -> float:
    obs = cirq.PauliString({Q[q]: PAULI[p] for q, p in enumerate(label) if p != "I"})
    return float(obs.expectation_from_state_vector(_psi(_prepare(name)), {q: i for i, q in enumerate(Q)}).real)


@lru_cache(maxsize=None)
def shadow(name, n=common.SNAPSHOTS, seed=common.SEED):
    recipes, u = common.draw_settings(n, seed)
    return recipes, common.draw_outcomes(setting_probs(name), recipes, u)


def shadow_estimate(name, label, n=common.SNAPSHOTS, seed=common.SEED):
    return common.estimate(label, *shadow(name, n, seed))

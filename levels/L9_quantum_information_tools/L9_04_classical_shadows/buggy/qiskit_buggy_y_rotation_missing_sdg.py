"""L9-04 BUGGY (qiskit): y_rotation_missing_sdg.

The Y-basis rotation forgets S^dagger before H, so a qubit "measured in Y" is really measured in X. The
recipes still say Y, so every observable with a Y is estimated from X data.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l9_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def prepare(name) -> QuantumCircuit:
    qc = QuantumCircuit(common.N_QUBITS)
    for op in common.STATES[name]:
        getattr(qc, op[0])(*op[1:])
    return qc


def rotation(qc: QuantumCircuit, setting):
    for q, b in enumerate(setting):
        if b == "X":
            qc.h(q)
        elif b == "Y":
            qc.h(q)                                               # BUG: S^dagger missing, measures X


def build_circuit(name="ghz", setting=("X", "Y", "Z")) -> QuantumCircuit:
    qc = prepare(name)
    rotation(qc, setting)
    qc.measure_all()
    return qc


@lru_cache(maxsize=None)
def setting_probs(name) -> dict:
    out = {}
    for s in common.SETTINGS:
        qc = prepare(name)
        rotation(qc, s)
        out[s] = Statevector(qc.reverse_bits()).probabilities()  # q0-first
    return out


def exact(name, label) -> float:
    return float(Statevector(prepare(name)).expectation_value(SparsePauliOp(label[::-1])).real)


@lru_cache(maxsize=None)
def shadow(name, n=common.SNAPSHOTS, seed=common.SEED):
    recipes, u = common.draw_settings(n, seed)
    return recipes, common.draw_outcomes(setting_probs(name), recipes, u)


def shadow_estimate(name, label, n=common.SNAPSHOTS, seed=common.SEED):
    return common.estimate(label, *shadow(name, n, seed))

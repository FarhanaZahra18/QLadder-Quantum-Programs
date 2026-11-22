"""L9-04 Classical shadows (Qiskit).

Statevector probabilities for each of the 27 measurement settings (cached), random settings and outcomes from
common with a fixed seed, then the shadow estimates of several Pauli observables.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l9_04_common", Path(__file__).parent / "common.py")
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
            qc.sdg(q)
            qc.h(q)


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


if __name__ == "__main__":
    print(build_circuit().draw())
    for name in common.STATES:
        print(f"{name}: {common.SNAPSHOTS} snapshots")
        print(f"  {'observable':<10} {'exact':>7} {'shadow':>16}")
        for label in common.OBSERVABLES:
            est, se = shadow_estimate(name, label)
            print(f"  {label:<10} {exact(name, label):+7.3f} {est:+8.3f} ± {se:.3f}")

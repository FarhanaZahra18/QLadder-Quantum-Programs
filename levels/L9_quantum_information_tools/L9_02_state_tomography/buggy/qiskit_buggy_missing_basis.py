"""L9-02 BUGGY (qiskit): missing_basis.

Only X and Z settings are measured (4 instead of 9), so every Pauli expectation with a Y is taken as 0.
For states with real amplitudes and no Y correlations this changes nothing.
"""
import importlib.util
from itertools import product
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l9_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
BASES = ("X", "Z")                                                # BUG: the Y basis is never measured
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])


def depol(p):
    return Kraus([np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)])


def prepare(name: str) -> DensityMatrix:
    rho = DensityMatrix.from_label("00")
    for op in common.STATES[name]:
        if op[0] == "depol":
            rho = rho.evolve(depol(op[1]), [op[2]])
        else:
            qc = QuantumCircuit(2)
            getattr(qc, op[0])(*op[1:])
            rho = rho.evolve(qc)
    return rho


def true_state(name: str) -> np.ndarray:
    return prepare(name).reverse_qargs().data                     # q0-first


def rotation(setting) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for q, b in enumerate(setting):
        if b == "X":
            qc.h(q)
        elif b == "Y":
            qc.sdg(q)
            qc.h(q)
    return qc


def build_circuit(name="noisy_complex", setting=("Y", "X")) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.STATES[name]:
        if op[0] != "depol":
            getattr(qc, op[0])(*op[1:])
    qc.compose(rotation(setting), inplace=True)
    qc.measure_all()
    return qc


def setting_probs(name: str) -> dict:
    rho = prepare(name)
    return {s: rho.evolve(rotation(s)).reverse_qargs().probabilities() for s in product(BASES, repeat=2)}


def tomography(name: str, shots=None, seed=common.SEED) -> np.ndarray:
    probs = setting_probs(name)
    if shots:
        rng = np.random.default_rng(seed)
        probs = {s: common.sample(p, shots, rng) for s, p in probs.items()}
    exp = {}
    for label in map("".join, product(common.PAULI_LABELS, repeat=2)):
        s = common.setting_for(label)
        exp[label] = common.expectation(probs[s], label) if s in probs else 0.0   # unmeasured: unknown -> 0
    return common.reconstruct(exp)

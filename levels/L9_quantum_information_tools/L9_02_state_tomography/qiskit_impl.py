"""L9-02 State tomography (Qiskit).

DensityMatrix simulation of the state, a basis rotation per Pauli setting, outcome probabilities, then linear
inversion (common.reconstruct). Shots are drawn from the exact probabilities with a fixed seed.
"""
import importlib.util
from itertools import product
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l9_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
BASES = ("X", "Y", "Z")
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


if __name__ == "__main__":
    print(build_circuit().draw())
    print(f"{'state':<14} {'T exact':>8} {f'T {common.SHOTS} shots':>13} {'min eigenvalue':>15} {'F after projection':>19}")
    for name in common.STATES:
        rho = true_state(name)
        noisy = tomography(name, common.SHOTS)
        print(f"{name:<14} {common.trace_distance(rho, tomography(name)):8.1e} {common.trace_distance(rho, noisy):13.4f} "
              f"{np.linalg.eigvalsh(noisy).min():15.4f} {common.fidelity(rho, common.physical(noisy)):19.4f}")
    print("reconstructed Bell state (real part):")
    print(np.round(tomography("bell").real, 3))

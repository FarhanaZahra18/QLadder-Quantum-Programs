"""L9-02 State tomography (Cirq).

Same settings, rotations (H; S**-1 then H) and linear inversion as qiskit_impl.py; probabilities are the
diagonal of the rotated density matrix from cirq.DensityMatrixSimulator.
"""
import importlib.util
from itertools import product
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
BASES = ("X", "Y", "Z")
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def _prepare(name):
    ops = []
    for op in common.STATES[name]:
        if op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[op[2]]))
        elif op[0] == "rx":
            ops.append(cirq.rx(op[1]).on(Q[op[2]]))
        elif op[0] == "h":
            ops.append(cirq.H(Q[op[1]]))
        elif op[0] == "cx":
            ops.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
        else:
            ops.append(cirq.depolarize(op[1]).on(Q[op[2]]))
    return ops


def _rotation(setting):
    ops = []
    for q, b in enumerate(setting):
        if b == "X":
            ops.append(cirq.H(Q[q]))
        elif b == "Y":
            ops += [cirq.S(Q[q]) ** -1, cirq.H(Q[q])]
    return ops


def _dm(ops):
    return SIM.simulate(cirq.Circuit(ops), qubit_order=Q).final_density_matrix


def true_state(name: str) -> np.ndarray:
    return _dm(_prepare(name))


def setting_probs(name: str) -> dict:
    return {s: np.real(np.diag(_dm(_prepare(name) + _rotation(s)))) for s in product(BASES, repeat=2)}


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
    for name in common.STATES:
        rho = true_state(name)
        print(f"{name:<14} T exact {common.trace_distance(rho, tomography(name)):.1e}   "
              f"T {common.SHOTS} shots {common.trace_distance(rho, tomography(name, common.SHOTS)):.4f}")

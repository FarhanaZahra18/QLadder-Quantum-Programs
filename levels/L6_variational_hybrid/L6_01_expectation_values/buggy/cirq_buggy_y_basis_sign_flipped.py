"""L6-01 BUGGY (cirq): y_basis_sign_flipped.

The Y-basis rotation uses S instead of S-dagger before H, so every measured Y factor comes out
with the wrong sign (the circuit measures -Y). The exact expectation path is still correct.
For real-amplitude states every term with an odd number of Y factors is 0, so the bug is invisible there.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
_OPS = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def ansatz(params) -> cirq.Circuit:
    a, b, c = params
    return cirq.Circuit([cirq.ry(a).on(Q[0]), cirq.rx(b).on(Q[1]), cirq.CNOT(Q[0], Q[1]), cirq.ry(c).on(Q[0])])


def observable(terms=common.TERMS) -> cirq.PauliSum:
    total = cirq.PauliSum()
    for coeff, label in terms:
        total += cirq.PauliString({Q[k]: _OPS[ch] for k, ch in enumerate(label) if ch != "I"}, coefficient=coeff)
    return total


def exact_expectation(params) -> float:
    return float(np.real(SIM.simulate_expectation_values(ansatz(params), observables=[observable()])[0]))


def rotate_to_z(label: str):
    ops = []
    for q, ch in enumerate(label):
        if ch == "X":
            ops.append(cirq.H(Q[q]))
        elif ch == "Y":
            ops += [cirq.S(Q[q]), cirq.H(Q[q])]     # BUG: S instead of S**-1, so this measures -Y
    return ops


def term_probs(params, label: str) -> dict:
    c = ansatz(params) + cirq.Circuit(rotate_to_z(label))
    s = SIM.simulate(c, qubit_order=Q).final_state_vector
    return {format(i, "02b"): float(abs(v) ** 2) for i, v in enumerate(s)}


def measured_term(params, label: str, shots=None) -> float:
    p = term_probs(params, label)
    return common.parity_expectation(common.sample(p, shots) if shots else p, label)


def measured_expectation(params, shots=None) -> float:
    return sum(c * measured_term(params, label, shots) for c, label in common.TERMS)


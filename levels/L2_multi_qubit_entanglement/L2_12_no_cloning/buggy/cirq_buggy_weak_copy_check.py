"""BUGGY VARIANT of L2-12 (Cirq).

Bug: the copy CHECK only compares Z-basis measurement probabilities of each qubit.
For |+>, the original is 50/50 and both "copies" are 50/50, so it wrongly reports "copied!".
A test oracle that looks at too little evidence "proves" something impossible.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)
PREP = {"0": [], "1": [cirq.X], "+": [cirq.H], "-": [cirq.X, cirq.H], "+i": [cirq.H, cirq.S]}
STATES = list(PREP)


def build_circuit(state: str = "+") -> cirq.Circuit:
    return cirq.Circuit(*[g(Q[0]) for g in PREP[state]], cirq.CNOT(*Q))  # the "copier"


def _sv(c: cirq.Circuit) -> np.ndarray:
    c = c + cirq.Circuit(cirq.I.on_each(*Q))
    return cirq.Simulator().simulate(c, qubit_order=Q).final_state_vector


def clone_attempt(state: str) -> np.ndarray:
    return _sv(build_circuit(state))


def perfect_copy(state: str) -> np.ndarray:
    return _sv(cirq.Circuit(*[g(q) for q in Q for g in PREP[state]]))


def is_perfect_copy(state: str) -> bool:
    # BUG: only compares per-qubit Z probabilities, should compare full states (fidelity)
    return np.allclose(common.z_marginals(clone_attempt(state)), common.z_marginals(perfect_copy(state)), atol=1e-6)


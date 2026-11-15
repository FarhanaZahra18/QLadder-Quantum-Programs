"""L5-13 BUGGY (cirq): price_bits_reversed.

The payoff rotation reads the price register in reverse bit order, so price i gets the payoff of
price rev(i) (e.g. i = 3 = 011 gets the payoff of 6 = 110). The distribution loading is still right.
With a uniform distribution the expected payoff is unchanged, so a uniform test case cannot see the bug.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_PRICE
Q = cirq.LineQubit.range(N + 1)
PRICE, OBJ = Q[:N], Q[N]
SIM = cirq.Simulator(dtype=np.complex128)


def load_distribution(probs):
    ops = []
    for prefix, theta in common.loader_angles(probs):
        level = len(prefix)
        if level == 0:
            ops.append(cirq.ry(theta).on(Q[0]))
        else:
            ops.append(cirq.ry(theta).on(Q[level]).controlled_by(*PRICE[:level], control_values=[int(c) for c in prefix]))
    return ops


def payoff_rotation():
    ops = []
    for i, theta in common.payoff_angles():
        bits = format(i, f"0{N}b")[::-1]                                             # BUG: price bits read in reverse order
        ops.append(cirq.ry(theta).on(OBJ).controlled_by(*PRICE, control_values=[int(c) for c in bits]))
    return ops


def a_operator(probs=common.PROBS):
    return load_distribution(probs) + payoff_rotation()


def grover(probs):
    A = a_operator(probs)
    return ([cirq.Z(OBJ)] + list(cirq.inverse(A)) + [cirq.X.on_each(*Q), cirq.Z(Q[-1]).controlled_by(*Q[:-1]),
            cirq.X.on_each(*Q)] + A)


def build_circuit(k: int = 1, probs=common.PROBS) -> cirq.Circuit:
    ops = a_operator(probs)
    for _ in range(k):
        ops += grover(probs)
    return cirq.Circuit(ops)


def _state(circuit):
    return SIM.simulate(circuit, qubit_order=Q).final_state_vector


def price_probs(probs=common.PROBS) -> np.ndarray:
    s = _state(cirq.Circuit(load_distribution(probs) + [cirq.I(OBJ)])).reshape(2 ** N, 2)
    return np.sum(np.abs(s) ** 2, axis=1)


def p_good(k: int, probs=common.PROBS) -> float:
    s = _state(build_circuit(k, probs)).reshape(2 ** N, 2)
    return float(np.sum(np.abs(s[:, 1]) ** 2))


def estimate_price(probs=common.PROBS) -> float:
    hits = common.counts_from_probs([p_good(k, probs) for k in common.SCHEDULE])
    return common.mlae(hits) * common.F_MAX


"""L5-13 BUGGY (pennylane): price_bits_reversed.

The payoff rotation reads the price register in reverse bit order, so price i gets the payoff of
price rev(i) (e.g. i = 3 = 011 gets the payoff of 6 = 110). The distribution loading is still right.
With a uniform distribution the expected payoff is unchanged, so a uniform test case cannot see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_PRICE
PRICE, OBJ = list(range(N)), N
dev = qml.device("default.qubit", wires=N + 1)


def load_distribution(probs):
    for prefix, theta in common.loader_angles(probs):
        level = len(prefix)
        if level == 0:
            qml.RY(theta, wires=0)
        else:
            qml.ctrl(qml.RY(theta, wires=level), control=PRICE[:level], control_values=[int(c) for c in prefix])


def payoff_rotation():
    for i, theta in common.payoff_angles():
        bits = format(i, f"0{N}b")[::-1]                                             # BUG: price bits read in reverse order
        qml.ctrl(qml.RY(theta, wires=OBJ), control=PRICE, control_values=[int(c) for c in bits])


def a_operator(probs):
    load_distribution(probs)
    payoff_rotation()


def grover(probs):
    qml.PauliZ(wires=OBJ)
    qml.adjoint(a_operator)(probs)
    qml.FlipSign([0] * (N + 1), wires=range(N + 1))
    a_operator(probs)


@qml.qnode(dev)
def _run(k, probs):
    a_operator(probs)
    for _ in range(k):
        grover(probs)
    return qml.probs(wires=OBJ)


@qml.qnode(dev)
def _prices(probs):
    load_distribution(probs)
    return qml.probs(wires=PRICE)


def price_probs(probs=common.PROBS) -> np.ndarray:
    return np.asarray(_prices(probs))


def p_good(k: int, probs=common.PROBS) -> float:
    return float(_run(k, probs)[1])


def estimate_price(probs=common.PROBS) -> float:
    hits = common.counts_from_probs([p_good(k, probs) for k in common.SCHEDULE])
    return common.mlae(hits) * common.F_MAX


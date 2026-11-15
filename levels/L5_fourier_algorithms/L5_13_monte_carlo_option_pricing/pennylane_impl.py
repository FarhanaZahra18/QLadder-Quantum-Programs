"""L5-13 Monte Carlo option pricing with amplitude estimation (PennyLane). Same steps as qiskit_impl.py.
Controlled rotations: qml.ctrl(qml.RY(...), control=..., control_values=bits). Reflection S0: qml.FlipSign on |0000>.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l5_13_common", Path(__file__).parent / "common.py")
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
        bits = format(i, f"0{N}b")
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


if __name__ == "__main__":
    print(qml.draw(_run)(1, common.PROBS))
    print("P(price):", np.round(price_probs(), 4).tolist())
    a = common.exact_a()
    print(f"a = P(objective = 1): circuit {p_good(0):.6f}   classical {a:.6f}")
    th = np.arcsin(np.sqrt(a))
    print("k | P(objective = 1) after Q^k A | sin^2((2k+1) theta_a)")
    for k in common.SCHEDULE:
        print(f"{k} | {p_good(k):.6f}                     | {np.sin((2 * k + 1) * th) ** 2:.6f}")
    print(f"option value: exact {common.exact_price():.6f}   amplitude estimation {estimate_price():.6f}")

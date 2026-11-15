"""L5-13 Monte Carlo option pricing with amplitude estimation (Cirq). Same steps as qiskit_impl.py.
Controlled rotations: cirq.ry(...).on(t).controlled_by(..., control_values=bits). S0: X all, multi-controlled Z, X all.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l5_13_common", Path(__file__).parent / "common.py")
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
        bits = format(i, f"0{N}b")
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


if __name__ == "__main__":
    print(build_circuit(0))
    print("P(price):", np.round(price_probs(), 4).tolist())
    a = common.exact_a()
    print(f"a = P(objective = 1): circuit {p_good(0):.6f}   classical {a:.6f}")
    th = np.arcsin(np.sqrt(a))
    print("k | P(objective = 1) after Q^k A | sin^2((2k+1) theta_a)")
    for k in common.SCHEDULE:
        print(f"{k} | {p_good(k):.6f}                     | {np.sin((2 * k + 1) * th) ** 2:.6f}")
    print(f"option value: exact {common.exact_price():.6f}   amplitude estimation {estimate_price():.6f}")

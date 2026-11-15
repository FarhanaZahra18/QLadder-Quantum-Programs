"""L5-13 Monte Carlo option pricing with amplitude estimation (Qiskit).

1. Load the price distribution into q0 q1 q2 (binary tree of controlled RYs, as in L3-10)
2. Rotate the objective q3 by RY(2 arcsin sqrt(f_i)) controlled on price = i   ->  P(q3 = 1) = E[payoff] / F_MAX
3. Amplitude estimation without a counting register: run Q^k A for k = 0, 1, 2, 4, record P(q3 = 1),
   fit theta_a by maximum likelihood (common.mlae).  Q = A S0 A^dag S_chi (L5-12, L4-07).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate, ZGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_13_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N_PRICE
PRICE, OBJ = list(range(N)), N


def load_distribution(qc, probs):
    for prefix, theta in common.loader_angles(probs):
        level = len(prefix)
        if level == 0:
            qc.ry(theta, 0)
        else:
            gate = RYGate(theta).control(level, ctrl_state=prefix[::-1], annotated=True)   # little-endian string
            qc.append(gate, PRICE[:level] + [level])


def payoff_rotation(qc):
    for i, theta in common.payoff_angles():
        bits = format(i, f"0{N}b")                                                   # q0 first
        qc.append(RYGate(theta).control(N, ctrl_state=bits[::-1], annotated=True), PRICE + [OBJ])


def a_operator(probs=common.PROBS) -> QuantumCircuit:
    qc = QuantumCircuit(N + 1, name="A")
    load_distribution(qc, probs)
    payoff_rotation(qc)
    return qc


def grover(probs) -> QuantumCircuit:
    A = a_operator(probs)
    qc = QuantumCircuit(N + 1, name="Q")
    qc.z(OBJ)                                            # S_chi: -1 on objective = 1
    qc.compose(A.inverse(), inplace=True)
    qc.x(range(N + 1))                                   # S0: -1 on |0000>
    qc.append(ZGate().control(N, annotated=True), list(range(N + 1)))
    qc.x(range(N + 1))
    qc.compose(A, inplace=True)
    return qc


def build_circuit(k: int = 1, probs=common.PROBS) -> QuantumCircuit:
    qc = a_operator(probs).copy()
    Q = grover(probs)
    for _ in range(k):
        qc.compose(Q, inplace=True)
    return qc


def price_probs(probs=common.PROBS) -> np.ndarray:
    qc = QuantumCircuit(N + 1)
    load_distribution(qc, probs)
    return Statevector.from_instruction(qc).probabilities(PRICE[::-1])


def p_good(k: int, probs=common.PROBS) -> float:
    return float(Statevector.from_instruction(build_circuit(k, probs)).probabilities([OBJ])[1])


def estimate_price(probs=common.PROBS) -> float:
    hits = common.counts_from_probs([p_good(k, probs) for k in common.SCHEDULE])
    return common.mlae(hits) * common.F_MAX


if __name__ == "__main__":
    print(a_operator().draw(fold=-1))
    print("prices  :", common.PRICES.tolist(), " strike", common.STRIKE)
    print("P(price):", np.round(price_probs(), 4).tolist())
    print("payoff  :", common.payoff().tolist())
    a = common.exact_a()
    print(f"a = P(objective = 1): circuit {p_good(0):.6f}   classical {a:.6f}")
    th = np.arcsin(np.sqrt(a))
    print("k | P(objective = 1) after Q^k A | sin^2((2k+1) theta_a)")
    for k in common.SCHEDULE:
        print(f"{k} | {p_good(k):.6f}                     | {np.sin((2 * k + 1) * th) ** 2:.6f}")
    print(f"option value: exact {common.exact_price():.6f}   amplitude estimation {estimate_price():.6f}"
          f"   ({common.SHOTS} shots per k)")

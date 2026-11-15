"""L5-13 BUGGY (qiskit): price_bits_reversed.

The payoff rotation reads the price register in reverse bit order, so price i gets the payoff of
price rev(i) (e.g. i = 3 = 011 gets the payoff of 6 = 110). The distribution loading is still right.
With a uniform distribution the expected payoff is unchanged, so a uniform test case cannot see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate, ZGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l5_13_common", Path(__file__).parent.parent / "common.py")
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
        bits = format(i, f"0{N}b")[::-1]                                             # BUG: price bits read in reverse order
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


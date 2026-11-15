"""L6-05 BUGGY (qiskit): mixer_before_cost.

Inside each layer the mixer comes before the cost layer. |+>^4 is an eigenstate of the mixer, so the
first mixer does nothing, and the last cost layer is diagonal, so it does not change any probability.
p = 2 therefore collapses to p = 1 with angles (gamma_1, beta_2). The optimiser still finds a good cut.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N


def cost_layer(qc, gamma, edges):
    for i, j in edges:
        qc.rzz(2 * gamma, i, j)


def mixer_layer(qc, beta):
    for k in range(N):
        qc.rx(2 * beta, k)


def qaoa(params, edges=common.EDGES) -> QuantumCircuit:
    qc = QuantumCircuit(N)
    qc.h(range(N))
    for gamma, beta in zip(params[0::2], params[1::2]):
        mixer_layer(qc, beta)            # BUG: mixer applied before the cost layer
        cost_layer(qc, gamma, edges)
    return qc


def build_circuit(params=common.START_P2) -> QuantumCircuit:
    return qaoa(params)


def probs(params, edges=common.EDGES) -> dict:
    p = Statevector.from_instruction(qaoa(params, edges)).probabilities_dict()
    return {b[::-1]: float(v) for b, v in p.items()}


def expected_cut(params, edges=common.EDGES) -> float:
    return common.expected_cut(probs(params, edges), edges)


def run(start=common.START_P2, edges=common.EDGES):
    return common.optimise(lambda p: expected_cut(p, edges), start)


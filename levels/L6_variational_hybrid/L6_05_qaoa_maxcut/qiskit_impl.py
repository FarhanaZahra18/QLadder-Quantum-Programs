"""L6-05 QAOA for MaxCut (Qiskit).

Split the 4 nodes into two sets so that as many of the 5 edges as possible cross between them.
QAOA with p = 2 layers: start in |+>^4, then (cost layer RZZ(2 gamma) on every edge, mixer layer RX(2 beta)
on every qubit) twice. Optimise (gamma, beta) to maximise the expected cut, then read the most likely bitstring.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_05_common", Path(__file__).parent / "common.py")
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
        cost_layer(qc, gamma, edges)
        mixer_layer(qc, beta)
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


if __name__ == "__main__":
    print(qaoa(common.START_P2).draw(fold=-1))
    print("edges", common.EDGES, "| max cut", common.max_cut(), "by", common.optimal_cuts())
    print("random guessing: expected cut", len(common.EDGES) / 2)
    for label, start in (("p = 1", common.START_P1), ("p = 2", common.START_P2)):
        params, hist = run(start)
        p = probs(params)
        best = min(p, key=lambda b: (-round(p[b], 9), b))          # ties: 0101 and 1010 are equally likely
        print(f"{label}: angles {np.round(params, 3)} | <C> = {hist[-1]:.4f} | ratio {hist[-1] / common.max_cut():.4f}"
              f" | P(optimal cut) = {common.p_optimal(p):.4f} | most likely {best} (cut {common.cut_value(best)})")

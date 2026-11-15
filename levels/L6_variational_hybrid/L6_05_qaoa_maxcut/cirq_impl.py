"""L6-05 QAOA for MaxCut (Cirq). Same circuit and optimiser as qiskit_impl.py:
cost layer cirq.ZZPowGate(exponent=2 gamma / pi, global_shift=-0.5) = exp(-i gamma ZZ) on every edge,
mixer layer cirq.rx(2 beta) on every qubit.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
Q = cirq.LineQubit.range(N)
SIM = cirq.Simulator(dtype=np.complex128)


def cost_layer(gamma, edges):
    return [cirq.ZZPowGate(exponent=2 * gamma / np.pi, global_shift=-0.5).on(Q[i], Q[j]) for i, j in edges]


def mixer_layer(beta):
    return [cirq.rx(2 * beta).on(q) for q in Q]


def qaoa(params, edges=common.EDGES) -> cirq.Circuit:
    ops = [cirq.H.on_each(*Q)]
    for gamma, beta in zip(params[0::2], params[1::2]):
        ops += cost_layer(gamma, edges)
        ops += mixer_layer(beta)
    return cirq.Circuit(ops)


def probs(params, edges=common.EDGES) -> dict:
    s = SIM.simulate(qaoa(params, edges), qubit_order=Q).final_state_vector
    return {format(i, f"0{N}b"): float(abs(a) ** 2) for i, a in enumerate(s)}


def expected_cut(params, edges=common.EDGES) -> float:
    return common.expected_cut(probs(params, edges), edges)


def run(start=common.START_P2, edges=common.EDGES):
    return common.optimise(lambda p: expected_cut(p, edges), start)


if __name__ == "__main__":
    print(qaoa(common.START_P2))
    print("edges", common.EDGES, "| max cut", common.max_cut(), "by", common.optimal_cuts())
    for label, start in (("p = 1", common.START_P1), ("p = 2", common.START_P2)):
        params, hist = run(start)
        p = probs(params)
        best = min(p, key=lambda b: (-round(p[b], 9), b))          # ties: 0101 and 1010 are equally likely
        print(f"{label}: angles {np.round(params, 3)} | <C> = {hist[-1]:.4f} | ratio {hist[-1] / common.max_cut():.4f}"
              f" | P(optimal cut) = {common.p_optimal(p):.4f} | most likely {best} (cut {common.cut_value(best)})")

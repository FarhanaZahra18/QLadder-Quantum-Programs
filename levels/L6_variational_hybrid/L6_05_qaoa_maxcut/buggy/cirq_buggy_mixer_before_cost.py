"""L6-05 BUGGY (cirq): mixer_before_cost.

Inside each layer the mixer comes before the cost layer. |+>^4 is an eigenstate of the mixer, so the
first mixer does nothing, and the last cost layer is diagonal, so it does not change any probability.
p = 2 therefore collapses to p = 1 with angles (gamma_1, beta_2). The optimiser still finds a good cut.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_05_common", Path(__file__).parent.parent / "common.py")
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
        ops += mixer_layer(beta)         # BUG: mixer applied before the cost layer
        ops += cost_layer(gamma, edges)
    return cirq.Circuit(ops)


def probs(params, edges=common.EDGES) -> dict:
    s = SIM.simulate(qaoa(params, edges), qubit_order=Q).final_state_vector
    return {format(i, f"0{N}b"): float(abs(a) ** 2) for i, a in enumerate(s)}


def expected_cut(params, edges=common.EDGES) -> float:
    return common.expected_cut(probs(params, edges), edges)


def run(start=common.START_P2, edges=common.EDGES):
    return common.optimise(lambda p: expected_cut(p, edges), start)


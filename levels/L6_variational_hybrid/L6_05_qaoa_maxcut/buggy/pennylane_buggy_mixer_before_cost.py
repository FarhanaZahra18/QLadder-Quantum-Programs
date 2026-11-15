"""L6-05 BUGGY (pennylane): mixer_before_cost.

Inside each layer the mixer comes before the cost layer. |+>^4 is an eigenstate of the mixer, so the
first mixer does nothing, and the last cost layer is diagonal, so it does not change any probability.
p = 2 therefore collapses to p = 1 with angles (gamma_1, beta_2). The optimiser still finds a good cut.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
dev = qml.device("default.qubit", wires=N)


def cost_layer(gamma, edges):
    for i, j in edges:
        qml.IsingZZ(2 * gamma, wires=[i, j])


def mixer_layer(beta):
    for k in range(N):
        qml.RX(2 * beta, wires=k)


@qml.qnode(dev)
def qaoa(params, edges=tuple(common.EDGES)):
    for k in range(N):
        qml.Hadamard(wires=k)
    for gamma, beta in zip(params[0::2], params[1::2]):
        mixer_layer(beta)                # BUG: mixer applied before the cost layer
        cost_layer(gamma, edges)
    return qml.probs(wires=range(N))


def probs(params, edges=common.EDGES) -> dict:
    p = np.asarray(qaoa(np.asarray(params), tuple(edges)))
    return {format(i, f"0{N}b"): float(v) for i, v in enumerate(p)}


def expected_cut(params, edges=common.EDGES) -> float:
    return common.expected_cut(probs(params, edges), edges)


def run(start=common.START_P2, edges=common.EDGES):
    return common.optimise(lambda p: expected_cut(p, edges), start)


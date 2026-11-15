"""L6-05 QAOA for MaxCut (PennyLane). Same circuit and optimiser as qiskit_impl.py:
cost layer qml.IsingZZ(2 gamma) on every edge, mixer layer qml.RX(2 beta) on every qubit.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_05_common", Path(__file__).parent / "common.py")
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
        cost_layer(gamma, edges)
        mixer_layer(beta)
    return qml.probs(wires=range(N))


def probs(params, edges=common.EDGES) -> dict:
    p = np.asarray(qaoa(np.asarray(params), tuple(edges)))
    return {format(i, f"0{N}b"): float(v) for i, v in enumerate(p)}


def expected_cut(params, edges=common.EDGES) -> float:
    return common.expected_cut(probs(params, edges), edges)


def run(start=common.START_P2, edges=common.EDGES):
    return common.optimise(lambda p: expected_cut(p, edges), start)


if __name__ == "__main__":
    print(qml.draw(qaoa)(common.START_P2))
    print("edges", common.EDGES, "| max cut", common.max_cut(), "by", common.optimal_cuts())
    for label, start in (("p = 1", common.START_P1), ("p = 2", common.START_P2)):
        params, hist = run(start)
        p = probs(params)
        best = min(p, key=lambda b: (-round(p[b], 9), b))          # ties: 0101 and 1010 are equally likely
        print(f"{label}: angles {np.round(params, 3)} | <C> = {hist[-1]:.4f} | ratio {hist[-1] / common.max_cut():.4f}"
              f" | P(optimal cut) = {common.p_optimal(p):.4f} | most likely {best} (cut {common.cut_value(best)})")

"""L9-09 BUGGY (cirq): elements_dont_sum_to_identity.

The SIC elements get weight 1/4 instead of 1/2, so they sum to I/2 and Tr(E_k rho) sums to 0.5. The Naimark
construction normalises V when it completes it to a unitary, so the circuit still gives the right outcome
probabilities: only checks on the elements themselves see the bug.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
GATES = {"x": cirq.X, "h": cirq.H, "s": cirq.S}


def povm(name: str) -> list:
    if name == "usd":
        c = 1 / (1 + common.OVERLAP)
        one, minus = np.diag([0, 1]), np.full((2, 2), 0.5) * np.array([[1, -1], [-1, 1]])
        e1, e2 = c * one, c * minus                                # "it was |+>", "it was |0>"
        return [e1, e2, np.eye(2) - e1 - e2]
    if name == "trine":
        return [2 / 3 * np.outer(t, t.conj()) for t in common.TRINE]
    if name == "sic":
        return [0.25 * np.outer(t, t.conj()) for t in common.TETRA]  # BUG: weight 1/4, elements sum to I/2
    raise KeyError(name)


def _prepare(inp):
    ops = []
    for op in common.INPUTS[inp]:
        if op[0] in GATES:
            ops.append(GATES[op[0]](Q[0]))
        elif op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[0]))
        else:
            ops.append(cirq.rz(op[1]).on(Q[0]))
    return ops


def build_circuit(name="sic", inp="generic") -> cirq.Circuit:
    u = cirq.MatrixGate(common.naimark_unitary(povm(name)))
    return cirq.Circuit(_prepare(inp) + [u.on(*Q), cirq.measure(*Q, key="k")])


def outcome_probs(name, inp) -> np.ndarray:
    c = cirq.Circuit(_prepare(inp) + [cirq.MatrixGate(common.naimark_unitary(povm(name))).on(*Q)])
    return np.abs(SIM.simulate(c, qubit_order=Q).final_state_vector) ** 2


def input_state(inp) -> np.ndarray:
    psi = cirq.Simulator(dtype=np.complex128).simulate(cirq.Circuit(_prepare(inp)), qubit_order=Q[:1]).final_state_vector
    return np.outer(psi, psi.conj())

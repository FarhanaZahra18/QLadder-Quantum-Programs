"""L9-14 BUGGY (cirq): angle_not_adapted.

The second measurement angle is not flipped when the first outcome is 1, so for m1 = 1 the chain applies
RZ(-theta_2) instead of RZ(theta_2). Branches with m1 = 0 are perfect, and every branch still has p = 1/8.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_14_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)
SIM = cirq.Simulator(dtype=np.complex128)
PAULI = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def _psi(ops):
    return SIM.simulate(cirq.Circuit(ops), qubit_order=Q).final_state_vector


def _graph(edges):
    return [cirq.H(q) for q in Q] + [cirq.CZ(Q[a], Q[b]) for a, b in edges]


def graph_state(name) -> np.ndarray:
    return _psi(_graph(common.GRAPHS[name]))


def stabilizer_values(name) -> list:
    psi = graph_state(name)
    out = []
    for l in common.stabilizer_labels(common.GRAPHS[name]):
        ps = cirq.PauliString({Q[k]: PAULI[c] for k, c in enumerate(l) if c != "I"})
        out.append(float(ps.expectation_from_state_vector(psi, {q: i for i, q in enumerate(Q)}).real))
    return out


def adapted_angles(angles, branch):
    t1, t2, t3 = angles
    m1, m2, _ = branch
    return t1, t2, (-1) ** m2 * t3                                # BUG: theta_2 not adapted to m1


def build_circuit(angles=common.ANGLE_SETS[0], branch=(0, 0, 0), inp="generic") -> cirq.Circuit:
    ops = []
    for op in common.INPUTS[inp]:
        ops.append(cirq.H(Q[0]) if op[0] == "h" else (cirq.ry if op[0] == "ry" else cirq.rz)(op[1]).on(Q[0]))
    ops += [cirq.H(Q[q]) for q in (1, 2, 3)] + [cirq.CZ(Q[q], Q[q + 1]) for q in range(common.N - 1)]
    for q, t in enumerate(adapted_angles(angles, branch)):
        ops += [cirq.rz(t).on(Q[q]), cirq.H(Q[q])]
    return cirq.Circuit(ops)


def correct(out, branch):
    m1, m2, m3 = branch
    x, z = np.array([[0, 1], [1, 0]]), np.diag([1, -1])
    if m2:
        out = z @ out
    if m1 ^ m3:
        out = x @ out
    return out


def run_branch(angles, branch, inp):
    psi = SIM.simulate(build_circuit(angles, branch, inp), qubit_order=Q).final_state_vector
    p, out = common.branch_output(psi, branch)
    return p, correct(out, branch)


def mbqc_fidelities(angles, inp) -> dict:
    target = common.target_unitary(angles) @ common.input_vector(inp)
    return {b: common.state_fidelity(run_branch(angles, b, inp)[1], target) for b in common.BRANCHES}

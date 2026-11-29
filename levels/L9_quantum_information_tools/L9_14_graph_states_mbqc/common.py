"""L9-14 shared data: graph states and measurement-based quantum computation (MBQC) on 4 qubits.

Graph state |G> = prod over edges CZ_(a,b) H^n |0...0>. Its stabilizers are K_v = X_v prod_{w ~ v} Z_w, one per
vertex. A star graph is a GHZ state up to H on the leaves.
MBQC on a 4-qubit line (cluster chain): put the input |psi> on q0, |+> on q1..q3, CZ along the chain. Measure
q0, q1, q2 one at a time "in the theta basis" (RZ(theta), H, measure Z). Each measurement with outcome m moves
the state one qubit along as X^m H RZ(theta). Because X flips the sign of a later RZ, the next angle must be
adapted: theta_2 -> (-1)^m1 theta_2, theta_3 -> (-1)^m2 theta_3. The output on q3 is then
    X^(m1 xor m3) Z^m2  H RZ(theta3) H RZ(theta2) H RZ(theta1) |psi>      (up to a global phase)
and the corrections Z^m2, X^(m1 xor m3) remove the byproduct. All 8 outcome branches happen with p = 1/8.
"""
from itertools import product

import numpy as np

N = 4
GRAPHS = {
    "line": ((0, 1), (1, 2), (2, 3)),
    "ring": ((0, 1), (1, 2), (2, 3), (3, 0)),
    "star": ((0, 1), (0, 2), (0, 3)),
}
ANGLE_SETS = ((0.3, 0.7, 1.1), (0.0, 0.0, 0.0), (np.pi / 2, np.pi / 2, np.pi / 2), (1.3, np.pi, 0.4))
INPUTS = {"0": [], "+": [("h",)], "generic": [("ry", 1.1), ("rz", 0.4)]}
BRANCHES = tuple(product((0, 1), repeat=3))
_H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)


def stabilizer_labels(edges, n=N) -> list:
    out = []
    for v in range(n):
        label = ["I"] * n
        label[v] = "X"
        for a, b in edges:
            if v in (a, b):
                label[b if a == v else a] = "Z"
        out.append("".join(label))                                 # q0 first
    return out


def rz(t):
    return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])


def target_unitary(angles) -> np.ndarray:
    u = np.eye(2)
    for t in angles:
        u = _H @ rz(t) @ u
    return u


def input_vector(inp) -> np.ndarray:
    v = np.array([1, 0], dtype=complex)
    for op in INPUTS[inp]:
        if op[0] == "h":
            v = _H @ v
        elif op[0] == "ry":
            t = op[1]
            v = np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]]) @ v
        else:
            v = rz(op[1]) @ v
    return v


def branch_output(psi4, branch):
    """Project q0..q2 of a q0-first 4-qubit state onto the outcomes; returns (probability, q3 state)."""
    out = np.asarray(psi4).reshape(2, 2, 2, 2)[branch]
    p = float(np.vdot(out, out).real)
    return p, out / np.sqrt(p)


def state_fidelity(a, b) -> float:
    return float(abs(np.vdot(a, b)) ** 2)

"""L7-09 shared data: cut one wire of a 4-qubit circuit into a 2-qubit and a 3-qubit fragment.

Full circuit:  RY(a) q0 · RY(b) q1 · CZ 0-1 | cut on q1 | RY(c) q1 · CNOT 1->2 · CNOT 2->3
Observable:    Z0 Z3

Wire cut (identity on one qubit):  rho = 1/2 * sum_P Tr(P rho) P,  P in I, X, Y, Z, with
    I = |0><0| + |1><1|          Z = |0><0| - |1><1|
    X = 2|+><+| - I              Y = 2|i><i| - I
Upstream fragment (q0, q1):   <Z0 P1> for P in I, X, Y, Z
Downstream fragment (q1, q2, q3): prepare q1 in |0>, |1>, |+>, |i>, then measure <Z3>

By hand: <Z0 Z3> = cos(a) cos(b) cos(c) - sin(b) sin(c).
"""
import numpy as np

A, B, C = 0.7, 0.5, 2.4
PAULIS = ("I", "X", "Y", "Z")
PREPS = ("0", "1", "+", "i")


def by_hand(a=A, b=B, c=C) -> float:
    return float(np.cos(a) * np.cos(b) * np.cos(c) - np.sin(b) * np.sin(c))


def full_numpy(a=A, b=B, c=C) -> float:
    """Reference <Z0 Z3> from a plain numpy statevector of the uncut circuit (q0 first)."""
    def ry(t):
        return np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]])

    def one(g, q):
        out = np.array([[1.0]])
        for k in range(4):
            out = np.kron(out, g if k == q else np.eye(2))
        return out

    def cnot(ctrl, tgt):
        m = np.zeros((16, 16))
        for i in range(16):
            bits = [(i >> (3 - k)) & 1 for k in range(4)]
            if bits[ctrl]:
                bits[tgt] ^= 1
            m[int("".join(map(str, bits)), 2), i] = 1
        return m

    psi = np.zeros(16)
    psi[0] = 1
    cz = np.diag([1.0 if not ((i >> 3) & 1 and (i >> 2) & 1) else -1.0 for i in range(16)])
    for u in (one(ry(a), 0), one(ry(b), 1), cz, one(ry(c), 1), cnot(1, 2), cnot(2, 3)):
        psi = u @ psi
    z = np.diag([1.0, -1.0])
    return float(psi @ np.kron(np.kron(np.kron(z, np.eye(2)), np.eye(2)), z) @ psi)

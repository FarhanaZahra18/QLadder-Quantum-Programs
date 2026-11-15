"""L6-08 shared settings and classical reference for variational quantum deflation (VQD).

H = 0.8 X0 + 0.6 X1 + 0.3 Z0Z1 + 0.4 Z0 on 2 qubits, eigenvalues -1.5329, -0.3875, 0.3875, 1.5329.
Ansatz (6 parameters, q0 first): RY RY, then 2 x [ CNOT(q0 -> q1), RY RY ].
VQD: find level k by minimising   E(t) + BETA * sum_{j<k} |<psi_j|psi(t)>|^2
The penalty pushes the new state away from every state already found. BETA must exceed the energy gaps.
Optimiser: gradient descent with parameter-shift gradients (the penalty is the expectation value of the
projector |psi_j><psi_j|, so the same shift rule applies). Fixed starts, so all frameworks follow one path.
"""
import numpy as np

TERMS = [(0.8, "XI"), (0.6, "IX"), (0.3, "ZZ"), (0.4, "ZI")]
LAYERS = 2
STARTS = [np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6]),
          np.array([-0.83, -0.53, 0.6, 0.16, -0.81, -0.13]),
          np.array([-0.04, -0.68, 0.47, -0.77, -0.22, 0.03])]
BETA, LR, STEPS = 3.0, 0.3, 80
SHIFT = np.pi / 2

_P = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Z": np.diag([1, -1])}


def matrix() -> np.ndarray:
    return sum(c * np.kron(_P[p[0]], _P[p[1]]) for c, p in TERMS)


def eigenvalues() -> np.ndarray:
    return np.linalg.eigvalsh(matrix())


def eigenvectors() -> np.ndarray:
    return np.linalg.eigh(matrix())[1]


def minimise(cost, start, lr=LR, steps=STEPS):
    t = np.array(start, dtype=float)
    for _ in range(steps):
        g = np.array([(cost(t + SHIFT * e) - cost(t - SHIFT * e)) / 2 for e in np.eye(len(t))])
        t = t - lr * g
    return t

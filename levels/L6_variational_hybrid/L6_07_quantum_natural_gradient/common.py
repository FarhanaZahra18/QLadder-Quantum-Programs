"""L6-07 shared settings and classical reference for the quantum natural gradient (QNG).

Ansatz (4 parameters, q0 first):  RY(t0) q0, RY(t1) q1, CNOT(q0 -> q1), RZ(t2) q0, RZ(t3) q1.
Cost H = 0.8 X0 + 0.6 X1 + 0.3 Z0 Z1.
Fubini-Study metric tensor  g_ij = Re[ <d_i psi|d_j psi> - <d_i psi|psi><psi|d_j psi> ],
with |d_i psi> = (1/2)|psi(t + pi e_i)> exactly, for gates exp(-i t P / 2).
Updates:  vanilla   t <- t - lr * grad
          QNG       t <- t - lr * (g + lam I)^-1 grad      (lam regularises a singular metric)
At t0 = t1 = 0 the state after the CNOT is |00>, so RZ(t2) and RZ(t3) do nothing: g has two zero rows.
Near that point (t0 = t1 = 0.01) g has an eigenvalue of about 1e-5, so an unregularised inverse explodes.
"""
import numpy as np

TERMS = [(0.8, "XI"), (0.6, "IX"), (0.3, "ZZ")]
START = np.array([0.4, 0.3, 0.5, 0.2])
SINGULAR = np.array([0.0, 0.0, 0.5, 0.2])                 # metric exactly singular here
NEAR_SINGULAR = np.array([0.01, 0.01, 0.5, 0.2])           # metric nearly singular: tiny eigenvalue
LR, STEPS, LAM = 0.1, 40, 0.01
SHIFT = np.pi / 2

_P = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1, -1])}


def matrix() -> np.ndarray:
    return sum(c * np.kron(_P[p[0]], _P[p[1]]) for c, p in TERMS)


def ground_energy() -> float:
    return float(np.linalg.eigvalsh(matrix())[0])


def state(t) -> np.ndarray:
    def ry(a):
        return np.array([[np.cos(a / 2), -np.sin(a / 2)], [np.sin(a / 2), np.cos(a / 2)]])

    def rz(a):
        return np.diag([np.exp(-1j * a / 2), np.exp(1j * a / 2)])

    cnot = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
    s = cnot @ np.kron(ry(t[0]), ry(t[1])) @ np.array([1, 0, 0, 0])
    return np.kron(rz(t[2]), rz(t[3])) @ s


def metric_from_states(state_fn, t) -> np.ndarray:
    """Fubini-Study metric from |psi(t)> and the pi-shifted states."""
    t = np.asarray(t, dtype=float)
    s = state_fn(t)
    d = [state_fn(t + np.pi * e) / 2 for e in np.eye(len(t))]
    n = len(t)
    return np.array([[np.real(np.vdot(d[i], d[j]) - np.vdot(d[i], s) * np.vdot(s, d[j])) for j in range(n)]
                     for i in range(n)])


def param_shift(energy, t) -> np.ndarray:
    t = np.asarray(t, dtype=float)
    return np.array([(energy(t + SHIFT * e) - energy(t - SHIFT * e)) / 2 for e in np.eye(len(t))])


def descend(energy, direction, start, lr=LR, steps=STEPS):
    """Generic loop: t <- t - lr * direction(t). Returns (t, history)."""
    t = np.array(start, dtype=float)
    hist = [energy(t)]
    for _ in range(steps):
        t = t - lr * direction(t)
        hist.append(energy(t))
    return t, hist

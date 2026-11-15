"""L5-10 shared constants and the classical reference for a linear combination of unitaries.

M = a0 I + a1 X + a2 Y + a3 Z with a_i >= 0, lambda = sum a_i.
Qubits (q0 first): q0 q1 = index register (q0 = most significant), q2 = system.
PREPARE:   |00> -> sum_i sqrt(a_i / lambda) |i>
SELECT:    |i>|psi> -> |i> U_i |psi>
UNPREPARE: PREPARE^dagger
Block encoding: (<00| x I) PREP^dag SELECT PREP (|00> x I) = M / lambda.
"""
import numpy as np

I2 = np.eye(2, dtype=complex)
PX = np.array([[0, 1], [1, 0]], dtype=complex)
PY = np.array([[0, -1j], [1j, 0]], dtype=complex)
PZ = np.array([[1, 0], [0, -1]], dtype=complex)
PAULIS = [I2, PX, PY, PZ]

ALPHAS = (1.0, 0.6, 0.3, 0.1)            # lambda = 2.0
UNIFORM = (0.5, 0.5, 0.5, 0.5)
COEFF_SETS = [ALPHAS, UNIFORM, (0.7, 0.0, 0.2, 0.4), (0.1, 0.2, 0.3, 0.9)]
INPUTS = [(0.0, 0.0), (np.pi, 0.0), (np.pi / 2, 0.0), (np.pi / 2, np.pi / 2), (1.0, 0.4), (2.2, -1.3)]


def matrix(alphas) -> np.ndarray:
    return sum(a * U for a, U in zip(alphas, PAULIS))


def lam(alphas) -> float:
    return float(np.sum(alphas))


def psi(theta: float, phi: float) -> np.ndarray:
    """P(phi) RY(theta) |0>."""
    return np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])


def _ratio(a, b):
    return 0.0 if b <= 0 else a / b


def angles_from_probs(p):
    """RY angles of the PREPARE tree for target probabilities p[0..3]."""
    t0 = 2 * np.arcsin(np.sqrt(p[2] + p[3]))
    ta = 2 * np.arcsin(np.sqrt(_ratio(p[1], p[0] + p[1])))
    tb = 2 * np.arcsin(np.sqrt(_ratio(p[3], p[2] + p[3])))
    return t0, ta, tb


def classical_apply(alphas, theta, phi):
    """(P(index = 00), normalised M psi)."""
    v = matrix(alphas) @ psi(theta, phi) / lam(alphas)
    n = np.linalg.norm(v)
    return float(n ** 2), v / n


def postselect(state):
    """state indexed q0-first. Returns (P(index = 00), normalised system state)."""
    s = np.asarray(state).reshape(4, 2)[0]
    n = np.linalg.norm(s)
    return float(n ** 2), s / n


def fidelity(a, b) -> float:
    return float(abs(np.vdot(a, b)) ** 2)

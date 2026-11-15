"""L5-09 shared constants and the classical reference for HHL on a 2x2 system.

A = [[3/2, 1/2], [1/2, 3/2]] = 1.5 I + 0.5 X    eigenvalues 2 on |+>, 1 on |->   condition number kappa = 2
U = e^{iAt} with t = pi/2, so U|lambda> = e^{2 pi i lambda/4}|lambda>: a 2-qubit clock reads lambda exactly.
b = RY(theta)|0> = cos(theta/2)|0> + sin(theta/2)|1>.
Qubits (q0 first): q0 ancilla, q1 q2 clock (q1 = most significant), q3 the b / x register.
"""
import numpy as np

A = np.array([[1.5, 0.5], [0.5, 1.5]])
N_CLOCK = 2
T_EVOL = np.pi / 2          # lambda * T_EVOL / (2 pi) * 2^N_CLOCK = lambda
C = 1.0                     # rotation constant, must be <= smallest eigenvalue
EIGENVALUES = (1, 2)
KAPPA = 2.0
THETAS = [0.0, np.pi, np.pi / 2, np.pi / 3, 2 * np.pi / 3, -np.pi / 4, 1.0]


def b_vec(theta: float) -> np.ndarray:
    return np.array([np.cos(theta / 2), np.sin(theta / 2)])


def classical_solution(theta: float) -> np.ndarray:
    """Normalised x = A^-1 b."""
    x = np.linalg.solve(A, b_vec(theta))
    return x / np.linalg.norm(x)


def classical_success(theta: float) -> float:
    """P(ancilla = 1) = ||C A^-1 b||^2."""
    return float(np.linalg.norm(C * np.linalg.solve(A, b_vec(theta))) ** 2)


def postselect(state: np.ndarray):
    """state indexed q0-first (anc, c0, c1, x). Returns (P(anc=1), normalised x amplitudes, leftover clock weight)."""
    s = np.asarray(state).reshape(2, 4, 2)
    good = s[1, 0]
    p1 = float(np.sum(np.abs(s[1]) ** 2))
    leftover = float(np.sum(np.abs(s[1, 1:]) ** 2))
    return p1, good / np.linalg.norm(good), leftover


def fidelity(psi: np.ndarray, theta: float) -> float:
    return float(abs(np.vdot(classical_solution(theta), psi)) ** 2)

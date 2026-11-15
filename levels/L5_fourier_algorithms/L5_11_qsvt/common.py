"""L5-11 shared constants and the classical reference for QSVT on the L5-10 block encoding.

Block encoding (from L5-10): U = PREP^dag SELECT PREP on 2 index qubits + 1 system qubit,
top-left block H = M / lambda with M = 1.0 I + 0.6 X + 0.3 Y + 0.1 Z, lambda = 2.
U is Hermitian and U^2 = I (SELECT applies Paulis), which QSVT/qubitization needs.
Qubits (q0 first): q0 q1 index (q0 = most significant), q2 system.

Projector phase  Pi_phi = exp(i phi (2 Pi - I)),  Pi = |00><00| on the index register.
QSVT sequence    U_Phi = Pi_phi0 U Pi_phi1 U ... U Pi_phid      (d calls to U, d + 1 phases)
Result           top-left block of U_Phi = P(H), with P computed by single-qubit QSP (Jordan's lemma).
"""
import numpy as np

PAULIS = [np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])]
ALPHAS = (1.0, 0.6, 0.3, 0.1)
LAMBDA = float(sum(ALPHAS))
H = sum(a * P for a, P in zip(ALPHAS, PAULIS)) / LAMBDA
EIGVALS, EIGVECS = np.linalg.eigh(H)

PHASE_SETS = [
    [0.5, 0.5],
    [0.3, -0.7, 1.1, 0.2],
    [np.pi / 4, 0.1, -0.4, 0.9, np.pi / 4],
    [1.2, 0.0, -0.3, 0.6, 0.0, -1.0],
]


def angles_from_probs(p):
    t0 = 2 * np.arcsin(np.sqrt(p[2] + p[3]))
    ta = 2 * np.arcsin(np.sqrt(p[1] / (p[0] + p[1])))
    tb = 2 * np.arcsin(np.sqrt(p[3] / (p[2] + p[3])))
    return t0, ta, tb


PREP_ANGLES = angles_from_probs(np.asarray(ALPHAS) / LAMBDA)


def qsp_poly(phases, a: float) -> complex:
    """Single-qubit QSP, reflection convention: <0| e^{i phi0 Z} R(a) e^{i phi1 Z} ... R(a) e^{i phid Z} |0>."""
    s = np.sqrt(max(0.0, 1 - a * a))
    R = np.array([[a, s], [s, -a]])
    out = np.diag(np.exp(1j * phases[0] * np.array([1, -1])))
    for phi in phases[1:]:
        out = out @ R @ np.diag(np.exp(1j * phi * np.array([1, -1])))
    return complex(out[0, 0])


def reference_block(phases) -> np.ndarray:
    """P(H) = sum_k P(lambda_k) |v_k><v_k|."""
    vals = np.array([qsp_poly(phases, a) for a in EIGVALS])
    return EIGVECS @ np.diag(vals) @ EIGVECS.conj().T


def chebyshev(d: int, x):
    return np.cos(d * np.arccos(np.clip(x, -1, 1)))


def chebyshev_matrix(d: int) -> np.ndarray:
    """T_d(H)."""
    return EIGVECS @ np.diag(chebyshev(d, EIGVALS)) @ EIGVECS.conj().T


TEST_STATES = [np.array([1, 0]), np.array([0, 1]), np.array([1, 1]) / np.sqrt(2),
               np.array([1, 1j]) / np.sqrt(2), np.array([0.6, 0.8j])]


def success_prob(block: np.ndarray, psi: np.ndarray) -> float:
    """P(index register reads 00) after the QSVT circuit on |00>|psi>."""
    return float(np.linalg.norm(block @ psi) ** 2)

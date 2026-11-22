"""L9-05 shared data: von Neumann entropy and the Schmidt decomposition of two-qubit pure states.

Any pure state of two qubits can be written |psi> = sum_i lambda_i |a_i>|b_i>  (Schmidt decomposition):
the lambda_i are the singular values of the 2 x 2 coefficient matrix C[j][k] = <jk|psi>.
Reduced state rho_A = Tr_B |psi><psi| has eigenvalues lambda_i^2, so the entanglement entropy is
    S(rho_A) = - sum_i lambda_i^2 log2 lambda_i^2   (in bits; 0 for product states, 1 for a Bell state)
and S(rho_A) = S(rho_B). Schmidt rank 1 <=> product state.
"""
import numpy as np

STATES = {
    "product": [("ry", 0.8, 0), ("ry", 1.3, 1)],
    "bell": [("h", 0), ("cx", 0, 1)],
    "partial": [("ry", 1.0, 0), ("cx", 0, 1)],                     # cos(0.5)|00> + sin(0.5)|11>
    "generic": [("ry", 0.4, 0), ("ry", 0.9, 1), ("cx", 0, 1), ("ry", 0.3, 1), ("rz", 0.7, 0)],
}
EXPECTED_BITS = {"product": 0.0, "bell": 1.0}


def schmidt(psi: np.ndarray):
    """(coefficients lambda_i in decreasing order, rank) from the q0-first statevector."""
    lam = np.linalg.svd(np.asarray(psi).reshape(2, 2), compute_uv=False)
    return lam, int(np.sum(lam > 1e-9))


def shannon_bits(p) -> float:
    p = np.asarray(p)
    p = p[p > 1e-15]
    return max(0.0, float(-np.sum(p * np.log2(p))))


def partial_formula(theta=1.0) -> float:
    return shannon_bits([np.cos(theta / 2) ** 2, np.sin(theta / 2) ** 2])

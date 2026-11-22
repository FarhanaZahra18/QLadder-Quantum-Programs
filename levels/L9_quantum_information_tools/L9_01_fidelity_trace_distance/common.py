"""L9-01 shared data: fidelity and trace distance between two-qubit states.

    F(rho, sigma) = ( Tr sqrt( sqrt(rho) sigma sqrt(rho) ) )^2       (1 = identical, 0 = orthogonal)
    T(rho, sigma) = 1/2 Tr |rho - sigma| = 1/2 sum |eigenvalues of rho - sigma|
For pure states F = |<psi|phi>|^2 and T = sqrt(1 - F). In general (Fuchs-van de Graaf):
    1 - sqrt(F) <= T <= sqrt(1 - F)
States are prepared by circuits (gates plus depolarising noise, p/3 for each of X, Y, Z).
"""
import numpy as np

STATES = {
    "psi1": [("ry", 0.4, 0), ("ry", 0.7, 1)],
    "psi2": [("ry", 1.1, 0), ("ry", 0.2, 1)],
    "bell": [("h", 0), ("cx", 0, 1)],
    "noisy_bell": [("h", 0), ("cx", 0, 1), ("depol", 0.2, 0)],     # 0.8 Bell + 0.2 the other three Bell states
    "mixed": [("depol", 0.75, 0), ("depol", 0.75, 1)],              # p = 3/4 on each qubit: I/4
    "noisy_product": [("ry", 0.4, 0), ("ry", 0.7, 1), ("depol", 0.3, 0), ("depol", 0.1, 1)],
}
PAIRS = (("psi1", "psi2"), ("bell", "noisy_bell"), ("noisy_bell", "mixed"), ("noisy_bell", "noisy_product"),
         ("noisy_product", "mixed"), ("psi1", "noisy_product"))
EXPECTED = {                                                     # exact values where they are easy to derive
    ("psi1", "psi2"): (np.cos(0.35) ** 2 * np.cos(0.25) ** 2, np.sqrt(1 - np.cos(0.35) ** 2 * np.cos(0.25) ** 2)),
    ("bell", "noisy_bell"): (0.8, 0.2),
    ("noisy_bell", "mixed"): ((np.sqrt(0.8) + 3 * np.sqrt(0.2 / 3)) ** 2 / 4, 0.55),
}


def psd_sqrt(m: np.ndarray) -> np.ndarray:
    """Square root of a positive semidefinite matrix via its eigen-decomposition.

    Eigenvalues below 1e-12 are set to 0: rounding noise of 1e-17 would otherwise add sqrt(1e-17) = 3e-9.
    """
    w, v = np.linalg.eigh((m + m.conj().T) / 2)
    return (v * np.sqrt(np.where(w > 1e-12, w, 0.0))) @ v.conj().T


def trace_distance(rho: np.ndarray, sigma: np.ndarray) -> float:
    return float(0.5 * np.sum(np.abs(np.linalg.eigvalsh(rho - sigma))))


def purity(rho: np.ndarray) -> float:
    return float(np.real(np.trace(rho @ rho)))

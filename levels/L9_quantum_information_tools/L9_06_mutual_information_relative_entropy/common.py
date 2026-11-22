"""L9-06 shared data: quantum mutual information and relative entropy (all in bits).

    S(rho)      = - Tr rho log2 rho                          (von Neumann entropy)
    I(A:B)      = S(A) + S(B) - S(AB)                         (0 for product states, up to 2 for two qubits)
    S(rho||sig) = Tr rho (log2 rho - log2 sig) >= 0           (Klein's inequality; 0 iff rho = sig)
    I(A:B)      = S(rho_AB || rho_A (x) rho_B)                (mutual information is a relative entropy)
The classical analogue: Shannon mutual information of the Z-basis outcomes. It never exceeds I(A:B)
(1 bit for a Bell state, which has I = 2).
"""
import numpy as np

STATES = {
    "product_pure": [("ry", 0.8, 0), ("ry", 1.3, 1)],
    "bell": [("h", 0), ("cx", 0, 1)],
    "classical": [("h", 0), ("cx", 0, 1), ("phase_flip", 0.5, 0)],       # 1/2 (|00><00| + |11><11|)
    "noisy_bell": [("h", 0), ("cx", 0, 1), ("depol", 0.2, 0)],
    "product_mixed": [("ry", 0.8, 0), ("depol", 0.3, 0), ("ry", 1.3, 1), ("depol", 0.1, 1)],
}
EXPECTED_MI = {"product_pure": 0.0, "bell": 2.0, "classical": 1.0, "product_mixed": 0.0}
PURE = ("product_pure", "bell")


def entropy(rho) -> float:
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-12]
    return max(0.0, float(-np.sum(w * np.log2(w))))


def _log2m(m):
    w, v = np.linalg.eigh((m + m.conj().T) / 2)
    return (v * np.log2(np.clip(w, 1e-300, None))) @ v.conj().T


def relative_entropy(rho, sigma) -> float:
    """S(rho || sigma) in bits; sigma must be full rank on the support of rho."""
    w, v = np.linalg.eigh((rho + rho.conj().T) / 2)
    keep = w > 1e-12
    rho_log_rho = np.sum(w[keep] * np.log2(w[keep]))
    return float(rho_log_rho - np.real(np.trace(rho @ _log2m(sigma))))


def classical_mi(rho) -> float:
    """Shannon mutual information of the Z outcomes (q0-first density matrix)."""
    p = np.real(np.diag(rho)).reshape(2, 2)
    pa, pb = p.sum(1), p.sum(0)
    nz = p > 1e-12
    return float(np.sum(p[nz] * np.log2(p[nz] / np.outer(pa, pb)[nz])))

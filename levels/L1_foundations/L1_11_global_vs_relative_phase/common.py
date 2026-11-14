"""Framework-independent helpers for L1-11 (plain NumPy, used by all three versions)."""
import numpy as np


def same_physical_state(a: np.ndarray, b: np.ndarray, atol: float = 1e-6) -> bool:
    """True if a and b differ only by a global phase: |<a|b>| = 1."""
    return bool(abs(abs(np.vdot(a, b)) - 1) < atol)


def bloch(sv: np.ndarray) -> np.ndarray:
    a, b = sv
    return np.array([2 * (np.conj(a) * b).real, 2 * (np.conj(a) * b).imag, abs(a) ** 2 - abs(b) ** 2])


def probs_x_basis(sv: np.ndarray) -> np.ndarray:
    """Probabilities of |+> and |-> (measure after an H gate)."""
    plus, minus = np.array([1, 1]) / np.sqrt(2), np.array([1, -1]) / np.sqrt(2)
    return np.array([abs(np.vdot(plus, sv)) ** 2, abs(np.vdot(minus, sv)) ** 2])

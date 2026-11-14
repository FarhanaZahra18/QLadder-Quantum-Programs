"""Framework-independent helpers for L2-11 (plain NumPy)."""
import numpy as np

X = np.array([[0, 1], [1, 0]]); Y = np.array([[0, -1j], [1j, 0]]); Z = np.array([[1, 0], [0, -1]])


def purity(rho: np.ndarray) -> float:
    """Tr(rho^2): 1 for a pure state, 0.5 for a maximally mixed qubit."""
    return float(np.real(np.trace(rho @ rho)))


def bloch(rho: np.ndarray) -> np.ndarray:
    """(<X>, <Y>, <Z>) = (Tr(rho X), Tr(rho Y), Tr(rho Z)). Length 1 = pure, 0 = maximally mixed."""
    return np.real([np.trace(rho @ P) for P in (X, Y, Z)])

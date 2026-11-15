"""Framework-independent helpers for L2-12 (plain NumPy). States are qubit-0-first."""
import numpy as np


def fidelity(a: np.ndarray, b: np.ndarray) -> float:
    """|<a|b>|^2: 1 = identical states, 0 = completely different."""
    return float(abs(np.vdot(a, b)) ** 2)


def z_marginals(sv2: np.ndarray) -> tuple[float, float]:
    """P(qubit 0 = 1) and P(qubit 1 = 1) from a 2-qubit state."""
    p = np.abs(sv2) ** 2  # |00>, |01>, |10>, |11>
    return float(p[2] + p[3]), float(p[1] + p[3])

"""Framework-independent helpers for L2-09 (plain NumPy)."""
import numpy as np


def concurrence(sv2: np.ndarray) -> float:
    a, b, c, d = sv2
    return float(2 * abs(a * d - b * c))


def concurrence_after_last_qubit_reads_0(sv3: np.ndarray) -> float:
    """Measure qubit 2 of a 3-qubit state (qubit-0-first), get 0: how entangled are qubits 0 and 1 now?"""
    kept = sv3[0::2]  # amplitudes where qubit 2 (last bit) = 0: |000>, |010>, |100>, |110>
    norm = np.linalg.norm(kept)
    return 0.0 if norm < 1e-12 else concurrence(kept / norm)

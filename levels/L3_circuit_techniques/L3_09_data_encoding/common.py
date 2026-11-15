"""L3-09 shared NumPy reference states (qubit-0-first) for the three encodings."""
import numpy as np


def basis_ref(bits: str):
    v = np.zeros(2 ** len(bits))
    v[int(bits, 2)] = 1
    return v


def angles(x, x_max: float):
    """Rescale data in [0, x_max] to angles in [0, pi] (so different values stay different)."""
    return np.pi * np.asarray(x, dtype=float) / x_max


def angle_ref(x, x_max: float):
    v = np.array([1.0])
    for a in angles(x, x_max):
        v = np.kron(v, [np.cos(a / 2), np.sin(a / 2)])
    return v


def amplitude_ref(x):
    x = np.asarray(x, dtype=float)
    n = int(np.ceil(np.log2(len(x))))
    v = np.zeros(2 ** n)
    v[: len(x)] = x
    return v / np.linalg.norm(v)


def fidelity(a, b) -> float:
    return float(abs(np.vdot(a, b)) ** 2)

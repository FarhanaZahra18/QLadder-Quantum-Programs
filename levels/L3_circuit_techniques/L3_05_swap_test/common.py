"""L3-05 shared NumPy helpers. A 1-qubit state is given as (theta, phi):
|psi> = cos(theta/2)|0> + e^{i phi} sin(theta/2)|1>   (made by RY(theta) then P(phi))."""
import numpy as np

PAIRS = {
    "identical":        ((1.0, 0.5), (1.0, 0.5)),
    "orthogonal 0,1":   ((0.0, 0.0), (np.pi, 0.0)),
    "|0> vs |+>":       ((0.0, 0.0), (np.pi / 2, 0.0)),
    "|+> vs |->":       ((np.pi / 2, 0.0), (np.pi / 2, np.pi)),
    "random":           ((0.7, 1.9), (2.1, -0.4)),
}


def ket(theta: float, phi: float):
    return np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])


def overlap_sq(a, b) -> float:
    """|<a|b>|^2, the true answer the swap test estimates."""
    return float(abs(np.vdot(ket(*a), ket(*b))) ** 2)


def p0_expected(a, b) -> float:
    return (1 + overlap_sq(a, b)) / 2

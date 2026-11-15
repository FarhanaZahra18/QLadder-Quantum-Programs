"""L3-07 shared NumPy helpers. State |psi> = cos(theta/2)|0> + e^{i phi} sin(theta/2)|1>
(made by RY(theta) then P(phi)). The Hadamard test estimates <psi|U|psi>."""
import numpy as np

PSI = (1.0, 0.5)
Z = np.diag([1, -1]).astype(complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]])
T = np.diag([1, np.exp(1j * np.pi / 4)])
S = np.diag([1, 1j])


def ry(t):
    return np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]], dtype=complex)


UNITARIES = {"Z": Z, "X": X, "Y": Y, "T": T, "S": S, "RY(0.8)": ry(0.8)}


def ket(theta: float, phi: float):
    return np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])


def expected(U, psi=PSI) -> complex:
    k = ket(*psi)
    return complex(np.vdot(k, np.asarray(U) @ k))

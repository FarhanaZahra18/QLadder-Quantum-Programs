"""L9-08 shared data: one-qubit quantum channels as Kraus operators.

A channel E(rho) = sum_k K_k rho K_k^dagger is trace preserving iff the Kraus operators are complete:
sum_k K_k^dagger K_k = I. Each channel moves the Bloch vector (x, y, z) in a known way:
    amplitude damping g : (sqrt(1-g) x, sqrt(1-g) y, g + (1-g) z)      energy loss (T1), |1> -> |0>
    phase damping    l  : (sqrt(1-l) x, sqrt(1-l) y, z)                 loss of coherence only (T2)
    depolarising     p  : (1 - 4p/3) (x, y, z)                           p/3 each of X, Y, Z
    bit flip         p  : (x, (1-2p) y, (1-2p) z)
Amplitude damping is also a unitary on the qubit plus one ancilla (Stinespring dilation): a controlled-RY
with sin^2(theta/2) = g, then CNOT ancilla -> qubit, then forget the ancilla.
"""
import numpy as np

CHANNELS = {"amplitude_damping": 0.3, "phase_damping": 0.4, "depolarising": 0.2, "bit_flip": 0.1}
INPUTS = {"0": [], "1": [("x",)], "+": [("h",)], "+i": [("h",), ("s",)], "generic": [("ry", 1.1), ("rz", 0.4)]}
_X = np.array([[0, 1], [1, 0]], dtype=complex)
_Y = np.array([[0, -1j], [1j, 0]])
_Z = np.diag([1, -1]).astype(complex)


def bloch(rho) -> np.ndarray:
    return np.real([np.trace(rho @ P) for P in (_X, _Y, _Z)])


def predicted_bloch(name: str, p: float, r) -> np.ndarray:
    x, y, z = r
    if name == "amplitude_damping":
        return np.array([np.sqrt(1 - p) * x, np.sqrt(1 - p) * y, p + (1 - p) * z])
    if name == "phase_damping":
        return np.array([np.sqrt(1 - p) * x, np.sqrt(1 - p) * y, z])
    if name == "depolarising":
        return (1 - 4 * p / 3) * np.array(r)
    if name == "bit_flip":
        return np.array([x, (1 - 2 * p) * y, (1 - 2 * p) * z])
    raise KeyError(name)


def completeness(ks) -> np.ndarray:
    return sum(k.conj().T @ k for k in ks)


def apply_kraus(ks, rho) -> np.ndarray:
    return sum(k @ rho @ k.conj().T for k in ks)


def dilation_angle(g: float) -> float:
    return 2 * np.arcsin(np.sqrt(g))

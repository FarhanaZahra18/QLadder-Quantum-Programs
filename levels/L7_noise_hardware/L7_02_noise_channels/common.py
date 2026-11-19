"""L7-02 shared states and classical reference for single-qubit noise channels.

A channel acts as rho -> sum_k K_k rho K_k^dagger, with Kraus operators satisfying sum_k K_k^dagger K_k = I
(so probabilities still sum to 1: Tr(rho) stays 1).
    bit flip     K = sqrt(1-p) I, sqrt(p) X                   Bloch vector: y, z shrink by (1 - 2p)
    phase flip   K = sqrt(1-p) I, sqrt(p) Z                   x, y shrink by (1 - 2p)
    depolarising K = sqrt(1-p) I, sqrt(p/3) X, Y, Z           all shrink by (1 - 4p/3)
"Error rate" here: the probability of reading 1 after bit flip on |0>, which is p.
"""
import numpy as np

I2 = np.eye(2, dtype=complex)
X = np.array([[0, 1], [1, 0]], dtype=complex)
Y = np.array([[0, -1j], [1j, 0]], dtype=complex)
Z = np.diag([1, -1]).astype(complex)
CHANNELS = ["bit_flip", "phase_flip", "depolarising"]
PS = [0.0, 0.1, 0.25, 0.5]
SHRINK = {"bit_flip": lambda p: np.array([1, 1 - 2 * p, 1 - 2 * p]),
          "phase_flip": lambda p: np.array([1 - 2 * p, 1 - 2 * p, 1]),
          "depolarising": lambda p: np.full(3, 1 - 4 * p / 3)}


def ket_rho(theta, phi) -> np.ndarray:
    k = np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])
    return np.outer(k, k.conj())


STATES = {"|0>": ket_rho(0, 0), "|+>": ket_rho(np.pi / 2, 0), "|+i>": ket_rho(np.pi / 2, np.pi / 2),
          "generic": ket_rho(1.1, 0.7)}


def bloch(rho) -> np.ndarray:
    return np.real([np.trace(rho @ P) for P in (X, Y, Z)])


def apply_kraus(rho, kraus) -> np.ndarray:
    return sum(k @ rho @ k.conj().T for k in kraus)


def completeness(kraus) -> np.ndarray:
    """sum_k K^dagger K, which must be the identity."""
    return sum(k.conj().T @ k for k in kraus)

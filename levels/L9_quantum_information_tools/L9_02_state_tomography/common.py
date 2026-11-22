"""L9-02 shared data: two-qubit state tomography by linear inversion.

Measure the state in the 9 Pauli settings (X, Y, Z on each qubit; X: H before measuring, Y: S^dagger then H).
Each setting gives 4 outcome probabilities. From them every Pauli expectation <P0 P1> follows (identity
positions read from any setting by ignoring that bit). Then
    rho = 1/4 sum over the 16 Pauli strings of <P0 P1> P0 (x) P1
With exact probabilities this is exact; with finite shots it is close, and may need a projection back onto
valid states (negative eigenvalues clipped, trace renormalised).
"""
from itertools import product

import numpy as np

STATES = {
    "product": [("ry", 0.4, 0), ("ry", 0.7, 1)],                      # real amplitudes, no Y correlations
    "bell": [("h", 0), ("cx", 0, 1)],
    "noisy_complex": [("ry", 0.4, 0), ("ry", 0.7, 1), ("cx", 0, 1), ("rx", 0.3, 1), ("depol", 0.1, 0)],
}
PAULI_LABELS = ("I", "X", "Y", "Z")
SHOTS = 4000
SEED = 5
_M = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1, -1])}


def pauli(label: str) -> np.ndarray:
    return np.kron(_M[label[0]], _M[label[1]])


def expectation(probs, label: str) -> float:
    """<P> from the 4 probabilities (q0-first) of the setting where the non-identity positions were measured."""
    signs = [(-1) ** sum(int(b) for b, p in zip(format(i, "02b"), label) if p != "I") for i in range(4)]
    return float(np.dot(signs, probs))


def setting_for(label: str) -> tuple:
    return tuple(p if p != "I" else "Z" for p in label)


def reconstruct(expectations: dict) -> np.ndarray:
    return sum(expectations[l] * pauli(l) for l in map("".join, product(PAULI_LABELS, repeat=2))) / 4


def physical(rho: np.ndarray) -> np.ndarray:
    w, v = np.linalg.eigh((rho + rho.conj().T) / 2)
    w = np.clip(w, 0, None)
    return (v * (w / w.sum())) @ v.conj().T


def sample(probs, shots=SHOTS, rng=None) -> np.ndarray:
    rng = rng or np.random.default_rng(SEED)
    p = np.clip(np.asarray(probs, float), 0, None)
    return rng.multinomial(shots, p / p.sum()) / shots


def fidelity(rho: np.ndarray, sigma: np.ndarray) -> float:
    def sq(m):
        w, v = np.linalg.eigh((m + m.conj().T) / 2)
        return (v * np.sqrt(np.where(w > 1e-12, w, 0.0))) @ v.conj().T
    s = sq(rho)
    return float(np.real(np.trace(sq(s @ sigma @ s))) ** 2)


def trace_distance(rho: np.ndarray, sigma: np.ndarray) -> float:
    return float(0.5 * np.sum(np.abs(np.linalg.eigvalsh(rho - sigma))))

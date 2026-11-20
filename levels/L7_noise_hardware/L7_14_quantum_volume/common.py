"""L7-14 shared data: Quantum Volume (QV) model circuits, heavy outputs and the pass test.

A width-n model circuit has n layers. Each layer shuffles the qubits with a random permutation, pairs
them up (perm[0]-perm[1], perm[2]-perm[3], ...) and applies an independent Haar-random two-qubit unitary
to each pair. Heavy outputs = bitstrings whose IDEAL probability is above the median.
    ideal heavy-output probability (HOP): about 0.85 for large n ((1 + ln 2) / 2)
    pure noise: 0.5 (half the bitstrings are heavy)
Width n passes if the average HOP minus 2 standard errors is above 2/3; QV = 2^n for the largest n
that passes (and all smaller widths pass).
Noise model: depolarising with strength LAM after every two-qubit block, so the state is f rho + (1 - f) I/N
with f = (1 - LAM)^(blocks), blocks = n * floor(n / 2), and HOP = f HOP_ideal + (1 - f) / 2.
Bitstrings and probabilities q0-first.
"""
import numpy as np

WIDTHS = (2, 3, 4)
CIRCUITS = 100
LAM = 0.10


def haar_unitary(rng, dim=4) -> np.ndarray:
    z = (rng.normal(size=(dim, dim)) + 1j * rng.normal(size=(dim, dim))) / np.sqrt(2)
    q, r = np.linalg.qr(z)
    return q * (np.diag(r) / np.abs(np.diag(r)))                 # fix phases: exactly Haar


def model(n: int, seed: int) -> list:
    """List of layers; each layer = (permutation, [unitary for each pair])."""
    rng = np.random.default_rng(1000 * n + seed)
    return [(rng.permutation(n).tolist(), [haar_unitary(rng) for _ in range(n // 2)]) for _ in range(n)]


def blocks(n: int) -> int:
    return n * (n // 2)


def heavy_set(ideal: np.ndarray) -> np.ndarray:
    return ideal > np.median(ideal)


def hop(measured: np.ndarray, ideal: np.ndarray) -> float:
    return float(measured[heavy_set(ideal)].sum())


def noisy_probs(ideal: np.ndarray, n: int, lam=LAM) -> np.ndarray:
    f = (1 - lam) ** blocks(n)
    return f * ideal + (1 - f) / len(ideal)


def passes(hops) -> tuple:
    h = np.asarray(hops, float)
    mean, se = float(h.mean()), float(h.std(ddof=1) / np.sqrt(len(h)))
    return mean, se, mean - 2 * se > 2 / 3


def quantum_volume(results: dict) -> int:
    """results[n] = pass flag. QV = 2^n for the largest n such that every width up to n passes."""
    qv = 1
    for n in sorted(results):
        if not results[n]:
            break
        qv = 2 ** n
    return qv

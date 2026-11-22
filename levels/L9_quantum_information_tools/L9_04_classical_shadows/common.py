"""L9-04 shared data: classical shadows with random Pauli measurements on 3 qubits.

Each snapshot: pick X, Y or Z at random for every qubit, rotate (X: H; Y: S^dagger then H), measure once.
For a Pauli string O = P0 P1 P2 the single-snapshot estimate is
    prod over non-identity positions k of ( 3 * s_k  if basis_k == P_k  else 0 ),  s_k = +1 / -1 outcome
Its average over snapshots is unbiased for <O>. The factor 3 undoes the 1/3 chance of the right basis;
the variance grows like 3^(weight), so local observables are cheap and global ones expensive.
One data set answers many observables (unlike tomography of each one separately).
"""
from itertools import product

import numpy as np

N_QUBITS = 3
STATES = {
    "ghz": [("h", 0), ("cx", 0, 1), ("cx", 1, 2)],
    "rotated": [("ry", 0.4, 0), ("rx", 0.9, 1), ("cx", 0, 2)],
}
OBSERVABLES = ("ZZI", "IZZ", "ZII", "XXX", "YYX", "XYY", "IYI", "XIZ", "IXI")
BASES = ("X", "Y", "Z")
SETTINGS = tuple(product(BASES, repeat=N_QUBITS))
SNAPSHOTS = 20000
SEED = 3


def draw_settings(n=SNAPSHOTS, seed=SEED):
    """Random basis per qubit per snapshot (indices into BASES), and uniform numbers for the outcomes."""
    rng = np.random.default_rng(seed)
    return rng.integers(3, size=(n, N_QUBITS)), rng.random(n)


def draw_outcomes(probs: dict, recipes, u) -> np.ndarray:
    """probs[setting] = 8 outcome probabilities (q0-first). Returns bits, shape (n, 3)."""
    bits = np.empty_like(recipes)
    for i, (r, x) in enumerate(zip(recipes, u)):
        cdf = np.cumsum(probs[tuple(BASES[k] for k in r)])
        k = min(int(np.searchsorted(cdf, x * cdf[-1])), 7)
        bits[i] = [int(b) for b in format(k, "03b")]
    return bits


def snapshot_values(label: str, recipes, bits) -> np.ndarray:
    v = np.ones(len(recipes))
    for k, p in enumerate(label):
        if p != "I":
            v *= np.where(recipes[:, k] == BASES.index(p), 3 * (1 - 2 * bits[:, k]), 0)
    return v


def estimate(label, recipes, bits):
    """(mean, standard error)."""
    v = snapshot_values(label, recipes, bits)
    return float(v.mean()), float(v.std(ddof=1) / np.sqrt(len(v)))


def exact_mean_of_estimator(label: str, probs: dict) -> float:
    """Average of the snapshot estimate over all 27 settings and 8 outcomes: equals <O> if nothing is wrong."""
    total = 0.0
    for s in SETTINGS:
        for k, p in enumerate(probs[s]):
            b = format(k, "03b")
            v = 1.0
            for q, pl in enumerate(label):
                if pl != "I":
                    v *= 3 * (1 - 2 * int(b[q])) if s[q] == pl else 0.0
            total += p * v
    return total / len(SETTINGS)

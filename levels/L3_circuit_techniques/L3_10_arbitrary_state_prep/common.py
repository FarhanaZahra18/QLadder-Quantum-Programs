"""L3-10 shared NumPy helpers: angles for the RY binary tree (real amplitudes, any sign).

Qubit k splits each block of amplitudes (fixed by the earlier qubits' values, the "prefix")
into a left half (qubit k = 0) and a right half (qubit k = 1):
    theta = 2 * atan2(|right half|, |left half|)        upper levels (norms are >= 0)
    theta = 2 * atan2(a1, a0)                            last level (keeps the SIGNS)
RY(theta)|0> = cos(theta/2)|0> + sin(theta/2)|1>, so the probabilities split correctly.
"""
import numpy as np


def normalise(v):
    v = np.asarray(v, dtype=float)
    return v / np.linalg.norm(v)


def tree_angles(v):
    """levels[k] = {prefix: theta} for qubit k; prefix is the bitstring of qubits 0..k-1."""
    v = normalise(v)
    n = int(np.log2(len(v)))
    levels = []
    for k in range(n):
        level = {}
        for p in range(2 ** k):
            prefix = format(p, f"0{k}b") if k else ""
            block = v[p * 2 ** (n - k):(p + 1) * 2 ** (n - k)]
            left, right = block[: len(block) // 2], block[len(block) // 2:]
            if k == n - 1:
                level[prefix] = 2 * np.arctan2(right[0], left[0])
            else:
                level[prefix] = 2 * np.arctan2(np.linalg.norm(right), np.linalg.norm(left))
        levels.append(level)
    return levels


def fidelity(a, b) -> float:
    return float(abs(np.vdot(a, b)) ** 2)


TARGETS = {
    "[1,2,3,4]":         [1, 2, 3, 4],
    "Bell-like [1,0,0,1]": [1, 0, 0, 1],
    "signs [1,-1,-1,1]": [1, -1, -1, 1],
    "signs [3,-1,2,-5]": [3, -1, 2, -5],
    "3q [1..8]":         [1, 2, 3, 4, 5, 6, 7, 8],
    "3q signs":          [0.5, -1, 0, 2, -0.3, 0.8, 1.1, -0.6],
}

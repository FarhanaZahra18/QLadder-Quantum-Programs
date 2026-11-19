"""L6-12 shared data, k-means loop and classical reference for quantum k-means with a swap test.

Each data point is an angle t, stored as the one-qubit state |t> = RY(t)|0> = cos(t/2)|0> + sin(t/2)|1>.
Distance between two points: d = 1 - |<a|b>|^2  (infidelity; |<a|b>|^2 = cos^2((a - b)/2)).
Swap test (ancilla q0, states on q1 and q2):  H, CSWAP(q0, q1, q2), H, measure q0
    P(q0 = 0) = (1 + |<a|b>|^2) / 2     so     |<a|b>|^2 = 2 P0 - 1.
k-means: assign each point to the nearest centroid (by swap-test distance), move each centroid to the mean
angle of its points, repeat until nothing changes.
"""
import numpy as np

K = 3
SEED = 4
CENTRES = [0.4, 1.6, 2.8]
DATA = np.concatenate([c + np.random.default_rng(SEED + i).normal(0, 0.15, 4) for i, c in enumerate(CENTRES)])
TRUE_LABELS = np.repeat(np.arange(K), 4)
INIT = np.array([0.0, 1.0, 2.0])
MAX_ITER = 10


def classical_overlap2(a, b) -> float:
    return float(np.cos((a - b) / 2) ** 2)


def classical_distance(a, b) -> float:
    return 1.0 - classical_overlap2(a, b)


def kmeans(distance, data=DATA, init=INIT, max_iter=MAX_ITER):
    """Returns (labels, centroids, iterations, distance matrix of the last assignment)."""
    cents = np.array(init, dtype=float)
    labels = None
    for it in range(1, max_iter + 1):
        dist = np.array([[distance(x, c) for c in cents] for x in data])
        new = np.argmin(dist, axis=1)
        if labels is not None and np.array_equal(new, labels):
            return labels, cents, it, dist
        labels = new
        cents = np.array([data[labels == k].mean() if np.any(labels == k) else cents[k] for k in range(len(cents))])
    return labels, cents, max_iter, dist

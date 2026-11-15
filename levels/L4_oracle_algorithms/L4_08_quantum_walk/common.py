"""L4-08 references (NumPy). Cycle of 16 sites, start at site 8.
* classical_probs: random walk, -1 or +1 with probability 1/2 each step.
* quantum_probs:   coined Hadamard walk simulated directly (coin x position), as a check
                   on the gate-level circuits."""
import numpy as np

N_POS = 4
SITES = 2 ** N_POS
START = SITES // 2
H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
COIN0 = np.array([1, 1j]) / np.sqrt(2)          # (|0> + i|1>)/sqrt(2): symmetric walk


def classical_probs(steps: int):
    p = np.zeros(SITES)
    p[START] = 1.0
    for _ in range(steps):
        p = 0.5 * np.roll(p, 1) + 0.5 * np.roll(p, -1)
    return p


def quantum_probs(steps: int, coin_every_step: bool = True):
    psi = np.zeros((2, SITES), dtype=complex)    # psi[coin, site]
    psi[:, START] = COIN0
    for t in range(steps):
        if coin_every_step or t == 0:
            psi = H @ psi
        psi = np.stack([np.roll(psi[0], -1), np.roll(psi[1], 1)])   # coin 0 -> left, coin 1 -> right
    return (np.abs(psi) ** 2).sum(axis=0)


def spread(p) -> float:
    """Standard deviation of the displacement from the start."""
    d = np.array([((x - START + SITES // 2) % SITES) - SITES // 2 for x in range(SITES)])
    mean = float(np.dot(p, d))
    return float(np.sqrt(np.dot(p, (d - mean) ** 2)))

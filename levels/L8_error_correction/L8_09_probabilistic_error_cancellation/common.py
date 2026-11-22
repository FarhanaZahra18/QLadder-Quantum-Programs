"""L8-09 shared data: probabilistic error cancellation (PEC).

Program and noise as in L8-07: LAYERS x [RY(0.4) q0 · RY(0.7) q1 · CNOT 0->1], observable <Z0 Z1>, and after
every gate depolarising noise D_p on each qubit it touched (P1 for RY, P2 for CNOT).

D_p shrinks the Bloch vector by f = 1 - 4p/3. Its inverse is not a physical channel, but it is a linear
combination of Pauli conjugations with real (some negative) weights, a quasi-probability distribution:
    D_p^-1 (rho) = c0 rho + c1 (X rho X + Y rho Y + Z rho Z),  c1 = (1 - 1/f) / 4 < 0,  c0 = 1 - 3 c1
PEC: at every noise location insert I, X, Y or Z with probability |c| / gamma (gamma = |c0| + 3 |c1|), run the
noisy circuit, multiply the result by the product of signs and by gamma_total = product of all gammas.
On average this equals the ideal value; the price is variance, multiplied by about gamma_total^2.
"""
from collections import Counter
from math import prod

import numpy as np

LAYERS = 3
OPS = [op for _ in range(LAYERS) for op in (("ry", 0.4, 0), ("ry", 0.7, 1), ("cx", 0, 1))]
P1, P2 = 0.005, 0.03
PAULIS = ("I", "X", "Y", "Z")
SAMPLES = 20000
SEED = 7


def locations(ops=OPS, p1=P1, p2=P2):
    """(gate index, qubit, p) for every noise location, in circuit order."""
    out = []
    for i, op in enumerate(ops):
        out += [(i, op[2], p1)] if op[0] == "ry" else [(i, op[1], p2), (i, op[2], p2)]
    return out


def quasi(p: float):
    """(c0, c1): weights of I and of each of X, Y, Z in the inverse of D_p."""
    f = 1 - 4 * p / 3
    c1 = (1 - 1 / f) / 4
    return 1 - 3 * c1, c1


def gamma(p: float) -> float:
    c0, c1 = quasi(p)
    return abs(c0) + 3 * abs(c1)


def gamma_total(locs=None) -> float:
    return prod(gamma(p) for _, _, p in (locations() if locs is None else locs))


def sample(n=SAMPLES, seed=SEED, locs=None):
    """Counter {(pauli index per location, ...): count}. The sign of a pattern is (-1)^(non-identity count)."""
    locs = locations() if locs is None else locs
    rng = np.random.default_rng(seed)
    cols = []
    for _, _, p in locs:
        c0, c1 = quasi(p)
        g = gamma(p)
        cols.append(rng.choice(4, size=n, p=[abs(c0) / g] + [abs(c1) / g] * 3))
    return Counter(map(tuple, np.array(cols).T))


def sign(pattern) -> int:
    return -1 if sum(k != 0 for k in pattern) % 2 else 1         # c0 > 0, c1 < 0


def combine(values: dict, counts: Counter, g_total: float):
    """values[pattern] = noisy expectation with that pattern inserted. Returns (estimate, standard error)."""
    n = sum(counts.values())
    terms = np.array([g_total * sign(pt) * values[pt] for pt, c in counts.items() for _ in range(c)])
    return float(terms.mean()), float(terms.std(ddof=1) / np.sqrt(n))

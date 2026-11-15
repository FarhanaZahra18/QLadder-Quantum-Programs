"""L6-05 shared graph, optimiser and classical reference for QAOA MaxCut.

Graph: 4 nodes, edges 0-1, 1-2, 2-3, 3-0 and the diagonal 0-2. Max cut = 4, by {0, 2} | {1, 3}:
bitstrings 0101 and 1010 (q0 first).
QAOA with p layers, parameters (gamma_1, beta_1, ..., gamma_p, beta_p):
    |+>^4,  then per layer:  cost  U_C = exp(-i gamma sum_edges Z_i Z_j)  =  RZZ(2 gamma) on every edge
                             mixer U_B = exp(-i beta sum_k X_k)          =  RX(2 beta) on every qubit
Expected cut <C> = sum_edges (1 - <Z_i Z_j>) / 2, computed from the measurement probabilities.
Optimiser: gradient ascent on <C> with central finite differences (gamma is shared by 5 gates, so the
single-gate shift rule of L6-02 does not apply as it is). Fixed start, so all frameworks follow one path.
"""
import itertools

import numpy as np

N = 4
EDGES = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]
TRIANGLE = [(0, 1), (1, 2), (2, 0)]
START_P2 = np.array([0.2, -0.2, 0.4, -0.2])
START_P1 = np.array([0.3, -0.3])
LR, STEPS, H = 0.1, 150, 1e-5
FIXED_ANGLES = [np.array([0.3, 0.6, 0.5, 0.3]), np.array([0.8, -0.2, 0.1, 0.9]), np.array([0.4, 0.4])]


def bitstrings(n=N):
    return ["".join(b) for b in itertools.product("01", repeat=n)]


def cut_value(bits: str, edges=EDGES) -> int:
    return sum(bits[i] != bits[j] for i, j in edges)


def max_cut(edges=EDGES, n=N) -> int:
    return max(cut_value(b, edges) for b in bitstrings(n))


def optimal_cuts(edges=EDGES, n=N):
    m = max_cut(edges, n)
    return [b for b in bitstrings(n) if cut_value(b, edges) == m]


def expected_cut(probs: dict, edges=EDGES) -> float:
    return float(sum(p * cut_value(b, edges) for b, p in probs.items()))


def classical_probs(params, edges=EDGES, n=N) -> dict:
    """Direct numpy simulation of the QAOA state (reference)."""
    zz = np.array([sum(1 if b[i] == b[j] else -1 for i, j in edges) for b in bitstrings(n)])
    psi = np.ones(2 ** n, dtype=complex) / np.sqrt(2 ** n)
    for g, beta in zip(params[0::2], params[1::2]):
        psi = np.exp(-1j * g * zz) * psi
        rx = np.array([[np.cos(beta), -1j * np.sin(beta)], [-1j * np.sin(beta), np.cos(beta)]])
        m = np.array([[1.0]])
        for _ in range(n):
            m = np.kron(m, rx)
        psi = m @ psi
    return {b: float(abs(a) ** 2) for b, a in zip(bitstrings(n), psi)}


def optimise(value, start, lr=LR, steps=STEPS, h=H):
    """Gradient ascent on value(params). Returns (params, history)."""
    p = np.array(start, dtype=float)
    hist = [value(p)]
    for _ in range(steps):
        g = np.array([(value(p + h * e) - value(p - h * e)) / (2 * h) for e in np.eye(len(p))])
        p = p + lr * g
        hist.append(value(p))
    return p, hist


def p_optimal(probs: dict, edges=EDGES) -> float:
    return float(sum(probs[b] for b in optimal_cuts(edges)))

"""L5-12 shared constants and classical reference for quantum amplitude estimation (QAE).

A = RY(theta) on one qubit: A|0> = sqrt(1-a)|0> + sqrt(a)|1>, a = sin^2(theta/2) = P(good = |1>).
Grover operator Q = A S0 A^dag S_chi with S_chi = I - 2|1><1| = Z and S0 = 2|0><0| - I = Z,
so Q = RY(2 theta): eigenphases +-theta = +-2 theta_a with a = sin^2(theta_a).
Phase estimation with M = 2^3 counting states gives m, and the estimate a_hat = sin^2(pi m / M).
Qubits (q0 first): q0 q1 q2 counting (q0 = most significant), q3 the A register.
"""
import numpy as np

N_COUNT = 3
M = 2 ** N_COUNT
EXACT_A = [np.sin(np.pi * k / M) ** 2 for k in range(1, M // 2)]      # 0.1464, 0.5, 0.8536
TEST_A = EXACT_A + [0.3, 0.05, 0.7]


def theta_for(a: float) -> float:
    return 2 * np.arcsin(np.sqrt(a))


def estimate(m: int) -> float:
    return float(np.sin(np.pi * m / M) ** 2)


def estimate_distribution(probs) -> dict:
    """P(a_hat) from P(m); m and M - m give the same estimate."""
    out = {}
    for m, p in enumerate(probs):
        if p > 1e-12:
            k = round(estimate(m), 6)
            out[k] = out.get(k, 0.0) + float(p)
    return out


def error_bound(a: float) -> float:
    """Brassard et al. bound with k = 1: holds with probability >= 8 / pi^2."""
    return 2 * np.pi * np.sqrt(a * (1 - a)) / M + np.pi ** 2 / M ** 2

"""L4-06 theory for Grover with N = 2^n items, M of them marked.
theta = asin(sqrt(M/N)).  After k iterations:  P(success) = sin^2((2k + 1) theta).
Best k: floor(pi / (4 theta))  (~ (pi/4) sqrt(N/M) for small M/N)."""
import numpy as np


def theta(n: int, m: int) -> float:
    return float(np.arcsin(np.sqrt(m / 2 ** n)))


def p_theory(n: int, m: int, k: int) -> float:
    return float(np.sin((2 * k + 1) * theta(n, m)) ** 2)


MARKED_SETS = [["101"], ["000"], ["011", "110"], ["001", "010", "111"]]

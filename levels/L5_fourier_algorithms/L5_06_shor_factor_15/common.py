"""L5-06 shared pieces for factoring N = 15.
mult_matrix(a): the permutation |y> -> |a*y mod 15> for y < 15 (|15> unchanged), on 4 qubits, q0-first.
true_order(a): the smallest r > 0 with a^r = 1 (mod 15)."""
from math import gcd

import numpy as np

N = 15
N_WORK = 4
T_COUNT = 4                      # every order mod 15 divides 16, so 4 counting qubits read it exactly
BASES = [2, 4, 7, 8, 11, 13, 14]


def mult_matrix(a: int, power: int = 1):
    k = pow(a, power, N)
    M = np.zeros((16, 16))
    for y in range(16):
        M[(k * y) % N if y < N else y, y] = 1
    return M


def true_order(a: int) -> int:
    r = 1
    while pow(a, r, N) != 1:
        r += 1
    return r


def factors_from_order(a: int, r: int):
    """Shor's classical step: if r is even and a^(r/2) != -1 mod N, gcd(a^(r/2) +- 1, N) are factors."""
    if r % 2:
        return None
    x = pow(a, r // 2, N)
    if x == N - 1:
        return None
    f = sorted({gcd(x - 1, N), gcd(x + 1, N)} - {1, N})
    return tuple(f) if f else None

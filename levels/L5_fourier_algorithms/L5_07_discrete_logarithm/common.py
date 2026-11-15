"""L5-07 shared pieces: discrete log in the multiplicative group mod p = 5, generator g = 2 (order r = 4).
Find x in h = g^x mod 5.  mult_matrix(k): |y> -> |k*y mod 5> for y < 5 (y = 5, 6, 7 unchanged), 3 qubits, q0-first."""
import numpy as np

P = 5
G = 2
R = 4               # order of g: 2^4 = 16 = 1 (mod 5); R must equal the size of each exponent register
N_EXP = 2           # qubits per exponent register (2^2 = 4 = R)
N_WORK = 3


def mult_matrix(k: int):
    M = np.zeros((8, 8))
    for y in range(8):
        M[(k * y) % P if 0 < y < P else y, y] = 1
    return M


def h_of(x: int) -> int:
    return pow(G, x, P)


def bits(v: int, n: int):
    return [int(c) for c in format(v, f"0{n}b")]

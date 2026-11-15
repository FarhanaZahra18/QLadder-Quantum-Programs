"""L5-08 shared facts for multiplication mod 15 on 4 qubits (q0-first, w0 = most significant bit).
Because 15 = 2^4 - 1:   2^k * y mod 15  = rotate y's 4 bits left by k   (y = 1..14)
                         -y mod 15       = 15 - y = NOT of every bit
So every a in {2, 4, 7, 8, 11, 13, 14} is a rotation, optionally followed by negation."""
N = 15
N_WORK = 4
T_COUNT = 4
BASES = [2, 4, 7, 8, 11, 13, 14]
GROUP = [1, 2, 4, 7, 8, 11, 13, 14]          # the values y reached from 1 (y = 0 and 15 never occur)

# a  ->  (left-rotation steps k, negate?)      a = +-2^k mod 15
RECIPE = {1: (0, False), 2: (1, False), 4: (2, False), 8: (3, False),
          14: (0, True), 13: (1, True), 11: (2, True), 7: (3, True)}


def true_order(a: int) -> int:
    r = 1
    while pow(a, r, N) != 1:
        r += 1
    return r

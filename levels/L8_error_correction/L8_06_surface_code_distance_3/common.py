"""L8-06 shared data: the distance-3 rotated surface code, 9 data qubits + 8 measurement qubits = 17.

Data qubits on a 3 x 3 grid (row-major):      Stabilisers (4 X-type, 4 Z-type, all commute):
    0 1 2                                      X: 0134, 4578 (bulk) and 12, 67 (top/bottom boundary)
    3 4 5                                      Z: 1245, 3467 (bulk) and 03, 58 (left/right boundary)
    6 7 8
Logical Z = Z0 Z1 Z2 (a row), logical X = X0 X3 X6 (a column): every logical operator has weight 3, so
the distance is 3 and any single-qubit error is corrected.

Syndromes: an X error on q flips the Z-type stabilisers containing q, a Z error the X-type ones. Two qubits
can share a syndrome (1 and 2, 6 and 7 for X errors) - fixing either is fine, because their product is a
stabiliser. The decoder is a lookup table built from these supports.
"""
N_DATA = 9
Z_SUPPORTS = ((1, 2, 4, 5), (3, 4, 6, 7), (0, 3), (5, 8))
X_SUPPORTS = ((0, 1, 3, 4), (4, 5, 7, 8), (1, 2), (6, 7))
STABILISERS = tuple(("Z", s) for s in Z_SUPPORTS) + tuple(("X", s) for s in X_SUPPORTS)
N = N_DATA + len(STABILISERS)                                     # 17: ancilla 9 + i measures STABILISERS[i]
LOGICAL_Z = (0, 1, 2)
LOGICAL_X = (0, 3, 6)
X_PIVOTS = (0, 5, 2, 6)                                           # one per X support, in no other X support
Z_PIVOTS = (1, 6, 0, 8)                                           # one per Z support, in no other Z support
STATES = ("0", "+")
ERRORS = ("x", "y", "z")


def _table(supports):
    table = {}
    for q in range(N_DATA):
        table.setdefault(tuple(q in s for s in supports), q)     # first qubit with this syndrome
    return table


X_TABLE = _table(Z_SUPPORTS)                                      # Z-type bits -> qubit to flip with X
Z_TABLE = _table(X_SUPPORTS)                                      # X-type bits -> qubit to flip with Z


def decode(bits):
    """8 syndrome bits (STABILISERS order) -> (qubit for X fix or None, qubit for Z fix or None)."""
    z_bits, x_bits = tuple(bits[:4]), tuple(bits[4:])
    fx = None if not any(z_bits) else X_TABLE.get(z_bits)
    fz = None if not any(x_bits) else Z_TABLE.get(x_bits)
    return fx, fz


def commutes(a, b) -> bool:
    return len(set(a) & set(b)) % 2 == 0

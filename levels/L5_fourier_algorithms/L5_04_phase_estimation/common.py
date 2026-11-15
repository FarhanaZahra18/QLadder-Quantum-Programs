"""L5-04 test cases: (name, U, eigenstate to prepare, true phase phi) with U|psi> = e^{2 pi i phi}|psi>."""
import numpy as np

N_COUNT = 3


def p_gate(theta):
    return np.diag([1, np.exp(1j * theta)])


T = p_gate(np.pi / 4)
S = p_gate(np.pi / 2)
Z = p_gate(np.pi)
X = np.array([[0, 1], [1, 0]], dtype=complex)

CASES = [
    ("T", T, "1", 1 / 8),
    ("S", S, "1", 2 / 8),
    ("P(3pi/4)", p_gate(3 * np.pi / 4), "1", 3 / 8),
    ("Z", Z, "1", 4 / 8),
    ("P(5pi/4)", p_gate(5 * np.pi / 4), "1", 5 / 8),
    ("X on |->", X, "-", 4 / 8),
    ("P(2pi/3)", p_gate(2 * np.pi / 3), "1", 1 / 3),   # not a multiple of 1/8
]

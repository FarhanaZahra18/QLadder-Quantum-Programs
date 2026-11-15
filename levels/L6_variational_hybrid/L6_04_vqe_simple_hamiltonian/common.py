"""L6-04 shared Hamiltonians, optimiser and classical reference for VQE.

Heisenberg model on 2 qubits:  H = XX + YY + ZZ.   Ground state: the singlet (|01> - |10>)/sqrt(2), E0 = -3.
Product-state Hamiltonian (control case):  H_p = Z0 + Z1 + 0.5 X0, whose ground state is a product state.
Ansatz (4 parameters):  RY(t0) RY(t1),  entangling CNOT(s),  RY(t2) RY(t3).
Optimiser: plain gradient descent with exact parameter-shift gradients (L6-02), fixed start, so every
framework follows exactly the same path.
"""
import numpy as np

HEISENBERG = [(1.0, "XX"), (1.0, "YY"), (1.0, "ZZ")]
PRODUCT = [(1.0, "ZI"), (1.0, "IZ"), (0.5, "XI")]
START = np.array([0.1, 0.2, 0.3, 0.4])
LR, STEPS = 0.1, 100
SHIFT = np.pi / 2

_P = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1, -1])}


def matrix(terms) -> np.ndarray:
    return sum(c * np.kron(_P[p[0]], _P[p[1]]) for c, p in terms)


def ground_energy(terms) -> float:
    return float(np.linalg.eigvalsh(matrix(terms))[0])


def ground_state(terms) -> np.ndarray:
    return np.linalg.eigh(matrix(terms))[1][:, 0]


def param_shift(energy, params) -> np.ndarray:
    p = np.asarray(params, dtype=float)
    return np.array([(energy(p + SHIFT * e) - energy(p - SHIFT * e)) / 2 for e in np.eye(len(p))])


def vqe(energy, start=START, lr=LR, steps=STEPS):
    """Returns (final parameters, energy history)."""
    p = np.array(start, dtype=float)
    history = [energy(p)]
    for _ in range(steps):
        p = p - lr * param_shift(energy, p)
        history.append(energy(p))
    return p, history

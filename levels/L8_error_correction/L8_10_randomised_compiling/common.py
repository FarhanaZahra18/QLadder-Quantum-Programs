"""L8-10 shared data: randomised compiling (Pauli twirling) of a CNOT with a coherent error.

Program: RY(0.4) q0 · RY(0.7) q1, then LAYERS CNOTs 0->1. Error model: every CNOT over-rotates its target,
CNOT -> RX(EPS) q1 · CNOT. Because X on the target commutes with CNOT, the coherent errors add up:
after L layers the state carries RX(L * EPS), so the infidelity grows like L^2 (amplitudes add).

Twirling: before each CNOT apply a random Pauli pair P_a (x) P_b, after it the pair P_c (x) P_d with
P_c (x) P_d = CNOT (P_a (x) P_b) CNOT (up to a sign). Without error the circuit is unchanged. With error, the
average over the 16 frames turns RX(EPS) into a Pauli channel: X on q1 with probability s = sin^2(EPS / 2).
These random flips add like probabilities: after L layers P(flip) = (1 - (1 - 2s)^L) / 2, about L s, so the
infidelity grows like L. Same error per gate, very different accumulation.
"""
from itertools import product

import numpy as np

EPS = 0.15
LAYERS = (1, 2, 4, 8)
THETAS = (0.4, 0.7)
PAULIS = ("I", "X", "Y", "Z")
SAMPLES = 400
SEED = 11
FRAMES = tuple(product(range(4), repeat=2))                       # (a, b): Pauli on q0, Pauli on q1

_M = {0: np.eye(2), 1: np.array([[0, 1], [1, 0]]), 2: np.array([[0, -1j], [1j, 0]]), 3: np.diag([1, -1])}
CNOT = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])   # q0-first basis |q0 q1>


def pauli2(a, b):
    return np.kron(_M[a], _M[b])


def _ry(t):
    return np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]])


def ideal_state(layers: int) -> np.ndarray:
    psi = np.kron(_ry(THETAS[0]), _ry(THETAS[1]))[:, 0]
    return np.linalg.matrix_power(CNOT, layers) @ psi


def flip_probability(eps: float = EPS) -> float:
    return float(np.sin(eps / 2) ** 2)


def predicted_infidelity_coherent(layers: int, eps: float = EPS) -> float:
    psi = ideal_state(layers)
    rx = np.kron(np.eye(2), np.cos(layers * eps / 2) * np.eye(2) - 1j * np.sin(layers * eps / 2) * _M[1])
    return float(1 - abs(np.vdot(psi, rx @ psi)) ** 2)


def predicted_infidelity_twirled(layers: int, eps: float = EPS) -> float:
    psi = ideal_state(layers)
    p = (1 - (1 - 2 * flip_probability(eps)) ** layers) / 2
    return float(p * (1 - abs(np.vdot(psi, pauli2(0, 1) @ psi)) ** 2))


def sample_frames(layers: int, n: int = SAMPLES, seed: int = SEED):
    rng = np.random.default_rng(seed + layers)
    return [tuple(FRAMES[i] for i in rng.integers(16, size=layers)) for _ in range(n)]


def all_frames(layers: int):
    return list(product(FRAMES, repeat=layers))


def fidelity_of_average(psi_ideal, states) -> float:
    """<psi| rho |psi> for rho = average of |phi><phi| over the given states."""
    return float(np.mean([abs(np.vdot(psi_ideal, phi)) ** 2 for phi in states]))

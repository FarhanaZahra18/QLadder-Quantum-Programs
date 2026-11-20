"""L7-13 shared data: random circuits on 4 qubits and cross-entropy benchmarking (XEB).

Random circuit (as in Google's 2019 experiment, scaled down): each of the d cycles applies a random gate from
{sqrt(X), sqrt(Y), sqrt(W)} to every qubit (never the same gate twice in a row on one qubit), then CZs in a
brickwork pattern on the line 0-1-2-3 (even cycles: 0-1 and 2-3; odd cycles: 1-2). One more layer of random
single-qubit gates comes before the measurement (without it, the last CZs would not change the probabilities).
After a few cycles the output probabilities look random (Porter-Thomas): a few bitstrings are much likelier.

Linear XEB fidelity of measured probabilities q against the ideal p (N = 2^n):
    F = (N sum_x q(x) p(x) - 1) / (N sum_x p(x)^2 - 1)
F = 1 for perfect sampling of the ideal distribution, F = 0 for uniform noise.
With global depolarising noise (strength LAM per cycle) the state is f rho_ideal + (1 - f) I/N, f = (1 - LAM)^d,
and then F = f exactly.  Bitstrings and probabilities are q0-first.
"""
import numpy as np

N_QUBITS = 4
DIM = 2 ** N_QUBITS
LAM = 0.03
DEPTHS = (1, 2, 4, 6, 8, 12)
CIRCUITS_PER_DEPTH = 3
SQX = np.array([[1, -1j], [-1j, 1]]) / np.sqrt(2)                       # sqrt(X) = RX(pi/2)
SQY = np.array([[1, -1], [1, 1]]) / np.sqrt(2)                          # sqrt(Y) = RY(pi/2)
W = (np.array([[0, 1], [1, 0]]) + np.array([[0, -1j], [1j, 0]])) / np.sqrt(2)
SQW = (np.eye(2) - 1j * W) / np.sqrt(2)                                 # sqrt(W) = exp(-i pi/4 W)
GATES = {"sx": SQX, "sy": SQY, "sw": SQW}


def cz_pairs(cycle: int):
    return [(0, 1), (2, 3)] if cycle % 2 == 0 else [(1, 2)]


def random_layers(depth: int, seed: int) -> list:
    """layers[c][q] = gate name for qubit q in layer c; depth + 1 layers (CZs follow the first depth layers)."""
    rng = np.random.default_rng(100 * depth + seed)
    layers, last = [], [None] * N_QUBITS
    for _ in range(depth + 1):
        layer = []
        for q in range(N_QUBITS):
            choice = rng.choice([g for g in GATES if g != last[q]])
            layer.append(str(choice))
            last[q] = choice
        layers.append(layer)
    return layers


def noisy_probs(ideal: np.ndarray, depth: int, lam=LAM) -> np.ndarray:
    f = (1 - lam) ** depth
    return f * ideal + (1 - f) / DIM


def xeb(measured: np.ndarray, ideal: np.ndarray) -> float:
    spread = DIM * np.dot(ideal, ideal) - 1
    if spread < 1e-6:
        raise ValueError("ideal distribution is (almost) uniform: XEB cannot tell signal from noise")
    return float((DIM * np.dot(measured, ideal) - 1) / spread)


def sample(probs: np.ndarray, shots: int, seed: int) -> np.ndarray:
    counts = np.random.default_rng(seed).multinomial(shots, probs / probs.sum())
    return counts / shots

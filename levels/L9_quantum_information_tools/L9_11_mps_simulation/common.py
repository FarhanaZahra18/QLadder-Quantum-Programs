"""L9-11 shared data: matrix product state (MPS) simulation of nearest-neighbour circuits on 10 qubits.

An MPS stores one tensor per qubit, A_k with shape (left bond, 2, right bond). A one-qubit gate changes one
tensor. A two-qubit gate on neighbours k, k+1 merges their tensors, applies the 4 x 4 gate, and splits again
with an SVD; keeping at most CHI singular values truncates the state. The bond dimension needed across a cut
is the Schmidt rank there, so low entanglement = small tensors (GHZ needs 2 for any n), while a generic
10-qubit state needs up to 2^5 = 32 in the middle. Entanglement entropy across cut k is the Shannon entropy
of the squared Schmidt values (L9-05).
"""
import numpy as np

N = 10
_H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)


def gate(name, *params) -> np.ndarray:
    """Matrix in the q0-first convention (for two-qubit gates: basis |q_k q_k+1>)."""
    if name == "h":
        return _H
    if name == "x":
        return np.array([[0, 1], [1, 0]])
    if name == "ry":
        t = params[0]
        return np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]])
    if name == "rz":
        t = params[0]
        return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])
    if name == "cx":                                               # control k, target k+1
        return np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
    if name == "cz":
        return np.diag([1, 1, 1, -1])
    raise KeyError(name)


def brickwork(layers, entangler, seed):
    rng = np.random.default_rng(seed)
    ops = []
    for layer in range(layers):
        for q in range(N):
            ops += [("ry", float(rng.uniform(0, np.pi)), q), ("rz", float(rng.uniform(0, 2 * np.pi)), q)]
        for q in range(layer % 2, N - 1, 2):
            ops.append((entangler, q, q + 1))
    return ops


CIRCUITS = {
    "ghz": [("h", 0)] + [("cx", k, k + 1) for k in range(N - 1)],
    "brick_cz": brickwork(4, "cz", seed=1),
    "brick_cx": brickwork(4, "cx", seed=2),
    "deep_cx": brickwork(10, "cx", seed=3),
}
CHIS = (2, 4, 8, 16, 32)


def schmidt_values(psi, cut: int) -> np.ndarray:
    """Singular values across the cut between qubit cut-1 and qubit cut (q0-first state vector)."""
    return np.linalg.svd(np.asarray(psi).reshape(2 ** cut, -1), compute_uv=False)


def schmidt_rank(psi, cut, tol=1e-10) -> int:
    return int(np.sum(schmidt_values(psi, cut) > tol))


def entropy_bits(psi, cut) -> float:
    p = schmidt_values(psi, cut) ** 2
    p = p[p > 1e-15]
    return max(0.0, float(-np.sum(p * np.log2(p))))


def fidelity(a, b) -> float:
    return float(abs(np.vdot(a, b)) ** 2 / (np.vdot(a, a).real * np.vdot(b, b).real))

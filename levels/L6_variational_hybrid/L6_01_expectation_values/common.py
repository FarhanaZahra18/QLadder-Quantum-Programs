"""L6-01 shared observable, test states and classical reference for expectation values.

State:  RY(a) on q0, RX(b) on q1, CNOT(q0 -> q1), RY(c) on q0          (q0 first everywhere)
Observable H = 0.5 ZZ - 0.8 XI + 0.3 IY + 0.2 YX   (label character k acts on qubit k)
<H> = sum_k c_k <P_k>. Each <P_k> can be found two ways:
  exact     : from the statevector (what Estimator / qml.expval / Cirq expectation values do)
  measured  : rotate each qubit into the Z basis (X: H,  Y: Sdg then H), measure, average the parity (-1)^(sum of bits)
"""
import numpy as np

TERMS = [(0.5, "ZZ"), (-0.8, "XI"), (0.3, "IY"), (0.2, "YX")]
REAL_PARAMS = [(0.7, 0.0, 0.4), (1.9, 0.0, -1.1), (np.pi / 2, 0.0, np.pi / 3)]   # b = 0: RY only, real amplitudes
COMPLEX_PARAMS = [(0.7, 0.4, 0.3), (1.2, -0.9, 0.5), (2.5, 1.3, -0.8)]
PARAMS = REAL_PARAMS + COMPLEX_PARAMS
SHOTS, SEED = 4000, 7

_P = {"I": np.eye(2), "X": np.array([[0, 1], [1, 0]]), "Y": np.array([[0, -1j], [1j, 0]]), "Z": np.diag([1, -1])}


def pauli_matrix(label: str) -> np.ndarray:
    m = np.array([[1.0]])
    for ch in label:
        m = np.kron(m, _P[ch])
    return m


def hamiltonian() -> np.ndarray:
    return sum(c * pauli_matrix(p) for c, p in TERMS)


def state(params) -> np.ndarray:
    a, b, c = params
    ry = np.array([[np.cos(a / 2), -np.sin(a / 2)], [np.sin(a / 2), np.cos(a / 2)]])
    rx = np.array([[np.cos(b / 2), -1j * np.sin(b / 2)], [-1j * np.sin(b / 2), np.cos(b / 2)]])
    ry_c = np.array([[np.cos(c / 2), -np.sin(c / 2)], [np.sin(c / 2), np.cos(c / 2)]])
    cnot = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
    psi = np.kron(ry, rx) @ np.array([1, 0, 0, 0])
    return np.kron(ry_c, np.eye(2)) @ cnot @ psi


def classical_term(params, label: str) -> float:
    psi = state(params)
    return float(np.real(np.vdot(psi, pauli_matrix(label) @ psi)))


def classical_expectation(params) -> float:
    psi = state(params)
    return float(np.real(np.vdot(psi, hamiltonian() @ psi)))


def parity_expectation(probs: dict, label: str) -> float:
    """probs: {bitstring q0-first: P}. Average of (-1)^(bits on non-identity qubits)."""
    total = 0.0
    for bits, p in probs.items():
        ones = sum(int(bits[k]) for k, ch in enumerate(label) if ch != "I")
        total += p * (-1) ** ones
    return float(total)


def sample(probs: dict, shots: int = SHOTS, seed: int = SEED) -> dict:
    """Shot-noise version of probs (same numbers for every framework)."""
    keys = sorted(probs)
    p = np.round([probs[k] for k in keys], 12)            # strip float noise so every framework samples the same
    counts = np.random.default_rng(seed).multinomial(shots, p / p.sum())
    return {k: n / shots for k, n in zip(keys, counts)}

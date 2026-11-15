"""L6-10 shared data, classifier and classical reference for a quantum kernel.

Feature map U(x) on 2 qubits, 2 repetitions (ZZ feature map, Havlicek et al. 2019):
    H H,  RZ(2 x0) RZ(2 x1),  CNOT,  RZ(2 (pi - x0)(pi - x1)) on q1,  CNOT
Kernel  k(x, x') = |<phi(x')|phi(x)>|^2 = P(00) after U(x) then U(x')^dagger   (compute-uncompute)
Classifier: kernel ridge regression, alpha = (K + LAM I)^-1 y, label = sign(sum_i alpha_i k(x, x_i)).
(A simple stand-in for an SVM that needs no extra package.)
Data: 40 seeded points in [0, pi]^2, labelled by a "teacher" built from the same kernel (4 support points),
so the task suits this kernel; classes balanced over all 40 points. First 20 train, last 20 test.
"""
import numpy as np

SEED, REPS, LAM = 3, 2, 0.1


def _phi(x) -> np.ndarray:
    h = np.array([[1, 1], [1, -1]]) / np.sqrt(2)

    def rz(t):
        return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])

    cnot = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
    s = np.array([1, 0, 0, 0], dtype=complex)
    for _ in range(REPS):
        s = np.kron(h, h) @ s
        s = np.kron(rz(2 * x[0]), rz(2 * x[1])) @ s
        s = cnot @ s
        s = np.kron(np.eye(2), rz(2 * (np.pi - x[0]) * (np.pi - x[1]))) @ s
        s = cnot @ s
    return s


def classical_kernel(a, b) -> float:
    return float(abs(np.vdot(_phi(b), _phi(a))) ** 2)


def _make_data():
    rng = np.random.default_rng(SEED)
    x = rng.uniform(0, np.pi, (40, 2))
    support, c = rng.uniform(0, np.pi, (4, 2)), np.array([1, -1, 1, -1])
    raw = np.array([sum(ci * classical_kernel(p, s) for ci, s in zip(c, support)) for p in x])
    y = np.sign(raw - np.median(raw))
    return x[:20], y[:20], x[20:], y[20:]


TRAIN_X, TRAIN_Y, TEST_X, TEST_Y = _make_data()


def fit(K, y, lam=LAM) -> np.ndarray:
    return np.linalg.solve(K + lam * np.eye(len(y)), y)


def accuracy(K_rows, alpha, y) -> float:
    return float(np.mean(np.sign(K_rows @ alpha) == y))

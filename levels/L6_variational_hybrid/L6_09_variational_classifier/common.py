"""L6-09 shared data, training loop and classical reference for a variational classifier.

Model (2 qubits, q0 first):  RY(x0) q0, RY(x1) q1   (angle encoding, L3-09)
                             RY(w0) q0, RY(w1) q1, CNOT(q0 -> q1), RY(w2) q0, RY(w3) q1
                             f(x) = <Z0> + b,   predicted label = sign(f(x))
Data: 40 points in [0, pi]^2 (seeded), labelled by a "teacher" model with known weights, so the task is
learnable; the teacher bias is chosen so the classes are exactly balanced. First 20 = train, last 20 = test.
Training: mean squared error, gradient descent, parameter-shift gradients for w, exact gradient for b.
"""
import numpy as np

SEED = 7
TEACHER_W = np.array([0.9, -1.3, 0.4, 2.1])
W0, B0 = np.full(4, 0.1), 0.0
LR, STEPS = 0.5, 60
SHIFT = np.pi / 2


def _ry(t):
    return np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]])


def model_z0(x, w) -> float:
    """Classical simulation of <Z0> for one input (reference)."""
    cnot = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
    s = np.kron(_ry(x[0]), _ry(x[1])) @ np.array([1.0, 0, 0, 0])
    s = np.kron(_ry(w[2]), _ry(w[3])) @ cnot @ np.kron(_ry(w[0]), _ry(w[1])) @ s
    return float(s @ np.diag([1, 1, -1, -1]) @ s)


def _make_data():
    x = np.random.default_rng(SEED).uniform(0, np.pi, (40, 2))
    raw = np.array([model_z0(p, TEACHER_W) for p in x])
    y = np.sign(raw - np.median(raw))
    return x[:20], y[:20], x[20:], y[20:]


TRAIN_X, TRAIN_Y, TEST_X, TEST_Y = _make_data()


def train(predict, x, y, w0=W0, b0=B0, lr=LR, steps=STEPS):
    """predict(w, X) -> array of <Z0>. Returns (w, b, loss history)."""
    w, b, hist = np.array(w0, dtype=float), float(b0), []
    for _ in range(steps):
        r = predict(w, x) + b - y
        hist.append(float(np.mean(r ** 2)))
        gw = [2 * np.mean(r * (predict(w + SHIFT * e, x) - predict(w - SHIFT * e, x)) / 2) for e in np.eye(len(w))]
        w, b = w - lr * np.array(gw), b - lr * 2 * float(np.mean(r))
    hist.append(float(np.mean((predict(w, x) + b - y) ** 2)))
    return w, b, hist


def accuracy(predict, w, b, x, y) -> float:
    return float(np.mean(np.sign(predict(w, x) + b) == y))

"""L6-11 shared data, training loop and classical reference for a data re-uploading classifier.

One qubit, LAYERS = 3. Each layer:  RY(x)  (upload the data)  then  RZ(a) RY(b) RZ(c)  (trainable).
f(x) = <Z>, label = sign(f(x)).
With x uploaded L times, f(x) is a Fourier series in x with frequencies up to L (Schuld et al., 2021).
Task: x in [0, 2 pi], label sign(sin 3x): 6 sign regions, needs frequency 3, so it needs 3 uploads.
Control task: label sign(cos x), only frequency 1.
Training: mean squared error, gradient descent, parameter-shift gradients. Fixed seeds and start.
"""
import numpy as np

LAYERS = 3
SEED, W_SEED = 1, 11
LR, STEPS = 0.5, 25
SHIFT = np.pi / 2
W0 = np.random.default_rng(W_SEED).uniform(-1, 1, 3 * LAYERS)

_X = np.random.default_rng(SEED).uniform(0, 2 * np.pi, 40)                 # 20 train, 20 test
TASKS = {
    "sin3x": (_X[:20], np.sign(np.sin(3 * _X[:20])), _X[20:], np.sign(np.sin(3 * _X[20:]))),
    "cosx": (_X[:20], np.sign(np.cos(_X[:20])), _X[20:], np.sign(np.cos(_X[20:]))),
}


def _ry(t):
    return np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]])


def _rz(t):
    return np.diag([np.exp(-1j * t / 2), np.exp(1j * t / 2)])


def model_z(x, w, uploads=range(LAYERS)) -> float:
    """Classical simulation of <Z> (reference)."""
    s = np.array([1, 0], dtype=complex)
    for layer, (a, b, c) in enumerate(np.asarray(w).reshape(LAYERS, 3)):
        if layer in uploads:
            s = _ry(x) @ s
        s = _rz(c) @ _ry(b) @ _rz(a) @ s
    return float(abs(s[0]) ** 2 - abs(s[1]) ** 2)


def train(predict_batch, x, y, w0=W0, lr=LR, steps=STEPS):
    """predict_batch(list of weight vectors, xs) -> array [n_weights, n_points] of <Z>.
    Each step needs f at w and at w +- shift for every weight: all of them go into ONE batched call.
    Returns (w, loss history)."""
    w, hist = np.array(w0, dtype=float), []
    eye = np.eye(len(w))
    for _ in range(steps):
        rows = [w] + [w + SHIFT * e for e in eye] + [w - SHIFT * e for e in eye]
        out = predict_batch(rows, x)
        r = out[0] - y
        hist.append(float(np.mean(r ** 2)))
        plus, minus = out[1:1 + len(w)], out[1 + len(w):]
        g = [2 * np.mean(r * (plus[i] - minus[i]) / 2) for i in range(len(w))]
        w = w - lr * np.array(g)
    hist.append(float(np.mean((predict_batch([w], x)[0] - y) ** 2)))
    return w, hist


def accuracy(predict_batch, w, x, y) -> float:
    return float(np.mean(np.sign(predict_batch([w], x)[0]) == y))


def run_task(predict_batch, task: str):
    xtr, ytr, xte, yte = TASKS[task]
    w, hist = train(predict_batch, xtr, ytr)
    return w, hist, accuracy(predict_batch, w, xtr, ytr), accuracy(predict_batch, w, xte, yte)

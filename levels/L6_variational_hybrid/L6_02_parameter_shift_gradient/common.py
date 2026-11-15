"""L6-02 shared constants and classical reference for parameter-shift gradients.

Circuit: RY(a) then RX(b) on one qubit.   Observable H = 0.6 Z + 0.8 X  (eigenvalues -1 and +1).
f(a, b) = <H> = 0.6 cos(a) cos(b) + 0.8 sin(a)
Parameter-shift rule (gates of the form exp(-i theta P / 2)):
    df/dtheta_i = [ f(theta + s e_i) - f(theta - s e_i) ] / (2 sin s),   usually s = pi/2 so the divisor is 2.
"""
import numpy as np

COEFFS = {"Z": 0.6, "X": 0.8}
SHIFT = np.pi / 2
POINTS = [(0.3, -0.7), (1.2, 0.4), (-2.0, 1.1), (2.6, -2.3), (0.1, 0.05)]
STATIONARY = [(np.arctan2(0.8, 0.6), 0.0), (np.arctan2(-0.8, -0.6), 0.0)]   # max (+1) and min (-1) of f
START, LR, STEPS = (0.4, 1.0), 0.4, 60
E_MIN = -1.0


def f(params) -> float:
    a, b = params
    return float(0.6 * np.cos(a) * np.cos(b) + 0.8 * np.sin(a))


def analytic_grad(params) -> np.ndarray:
    a, b = params
    return np.array([-0.6 * np.sin(a) * np.cos(b) + 0.8 * np.cos(a), -0.6 * np.cos(a) * np.sin(b)])


def finite_diff_grad(params, h: float = 1e-6) -> np.ndarray:
    p = np.asarray(params, dtype=float)
    return np.array([(f(p + h * e) - f(p - h * e)) / (2 * h) for e in np.eye(len(p))])


def gradient_descent(grad_fn, value_fn, start=START, lr=LR, steps=STEPS):
    """Plain gradient descent; returns the list of <H> values."""
    p = np.asarray(start, dtype=float)
    history = [value_fn(p)]
    for _ in range(steps):
        p = p - lr * np.asarray(grad_fn(p))
        history.append(value_fn(p))
    return history

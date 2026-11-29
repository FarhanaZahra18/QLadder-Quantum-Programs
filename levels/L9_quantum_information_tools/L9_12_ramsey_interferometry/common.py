"""L9-12 shared data: Ramsey interferometry, sensing a detuning (a phase that grows with time).

Sequence: H, free evolution for time t (phase RZ(DELTA * t), plus dephasing), then read one quadrature:
    cos quadrature: H, measure        P(1) = (1 - c(t) cos(DELTA t)) / 2
    sin quadrature: S^dagger, H       P(1) = (1 - c(t) sin(DELTA t)) / 2
with contrast c(t) = exp(-t / T2) (phase damping lambda = 1 - exp(-2 t / T2)).
From both quadratures: x = 1 - 2 P_cos, y = 1 - 2 P_sin, phase = atan2(y, x) = DELTA t (unwrapped), and
contrast sqrt(x^2 + y^2) = exp(-t / T2). A line fit gives DELTA (with its sign) and T2.
Standard quantum limit: with N independent runs at time t, the phase error is about 1 / sqrt(N), so the
detuning error is about 1 / (t sqrt(N)) - longer t helps until the contrast decays.
"""
import numpy as np

DELTA = 0.8                                                       # rad per microsecond
T2 = 6.0                                                          # microseconds
TIMES = tuple(float(t) for t in np.linspace(0.0, 12.0, 25))
SHOTS = 400
SEED = 8


def damping(t, t2=T2) -> float:
    return float(1 - np.exp(-2 * t / t2))


def predicted_p1(t, quadrature, delta=DELTA, t2=T2) -> float:
    c = np.exp(-t / t2)
    return float((1 - c * (np.cos(delta * t) if quadrature == "cos" else np.sin(delta * t))) / 2)


def sample(p1s, shots=SHOTS, seed=SEED) -> np.ndarray:
    rng = np.random.default_rng(seed)
    return rng.binomial(shots, np.clip(p1s, 0, 1)) / shots


def estimate(p_cos, p_sin, times=TIMES):
    """(DELTA estimate, T2 estimate) from P(1) in both quadratures."""
    t = np.asarray(times)
    x, y = 1 - 2 * np.asarray(p_cos), 1 - 2 * np.asarray(p_sin)
    phase = np.unwrap(np.arctan2(y, x))
    contrast = np.hypot(x, y)
    w = contrast ** 2                                             # trust high-contrast points more
    delta = float(np.sum(w * t * phase) / np.sum(w * t * t))      # line through the origin
    keep = contrast > 0.05
    slope = np.polyfit(t[keep], np.log(contrast[keep]), 1, w=np.sqrt(w[keep]))[0]
    return delta, float(-1 / slope)

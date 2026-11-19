"""L7-03 shared settings, fitting and classical reference for T1 and T2 decay.

An idle qubit for time t loses energy (T1) and phase (T2):
    population of |1>   rho_11(t) = rho_11(0) exp(-t / T1)
    coherence           rho_01(t) = rho_01(0) exp(-t / T2)
Channel = amplitude damping (gamma = 1 - exp(-t/T1)) then phase damping (lam). Amplitude damping already shrinks
the coherence by sqrt(1 - gamma) = exp(-t / (2 T1)), so phase damping only supplies the rest:
    sqrt(1 - lam) = exp(-t/T2) / exp(-t/(2 T1))   ->   lam = 1 - exp(-2t/T2 + t/T1)
This needs lam >= 0, i.e. T2 <= 2 T1 (a physical limit).
Experiments (times in microseconds):
    T1:      X, wait t, read P(1) = exp(-t/T1)
    Ramsey:  H, wait t, H, read P(0) = (1 + exp(-t/T2)) / 2     (no detuning)
"""
import numpy as np

T1, T2 = 50.0, 30.0
TIMES = np.arange(0, 101, 10, dtype=float)


def classical_p1(t, t1=T1) -> float:
    return float(np.exp(-t / t1))


def classical_ramsey_p0(t, t2=T2) -> float:
    return float((1 + np.exp(-t / t2)) / 2)


def fit_t1(times, p1) -> float:
    """Straight-line fit of ln P(1) against t: slope = -1/T1."""
    return float(-1 / np.polyfit(times, np.log(p1), 1)[0])


def fit_t2(times, p0) -> float:
    return float(-1 / np.polyfit(times, np.log(2 * np.asarray(p0) - 1), 1)[0])


def apply_kraus(rho, kraus) -> np.ndarray:
    return sum(k @ rho @ k.conj().T for k in kraus)

"""L7-04 shared settings and classical reference for coherent vs incoherent errors.

Repeat an X gate N times on |0>. After each X, an error acts:
    coherent    RX(eps) (a systematic over-rotation, a unitary)
    incoherent  bit flip with probability p (random; a mixture)
eps is chosen so that ONE gate has the same error for both:  sin^2(eps/2) = p = 0.01.
After N gates (infidelity = 1 - <ideal|rho|ideal>):
    coherent    sin^2(N eps / 2)        ~ N^2 p   (amplitudes add up)
    incoherent  (1 - (1 - 2p)^N) / 2    ~ N p     (probabilities add up)
Coherent errors keep the state pure; incoherent errors lower the purity.
Classify by the growth exponent: slope of log(infidelity) vs log(N) for N = 1, 2, 4, 8.
"""
import numpy as np

P = 0.01
EPS = 2 * np.arcsin(np.sqrt(P))
NS = [1, 2, 4, 8, 16, 32]
FIT_NS = [1, 2, 4, 8]


def ideal_state(n) -> np.ndarray:
    return np.diag([1.0, 0.0]) if n % 2 == 0 else np.diag([0.0, 1.0])


def infidelity(rho, n) -> float:
    return float(1 - np.real(np.trace(ideal_state(n) @ rho)))


def purity(rho) -> float:
    return float(np.real(np.trace(rho @ rho)))


def classical_coherent(n) -> float:
    return float(np.sin(n * EPS / 2) ** 2)


def classical_incoherent(n) -> float:
    return float((1 - (1 - 2 * P) ** n) / 2)


def growth_exponent(infid_by_n: dict) -> float:
    x = np.log(FIT_NS)
    y = np.log([infid_by_n[n] for n in FIT_NS])
    return float(np.polyfit(x, y, 1)[0])


def classify(infid_by_n: dict) -> str:
    return "coherent" if growth_exponent(infid_by_n) > 1.5 else "incoherent"

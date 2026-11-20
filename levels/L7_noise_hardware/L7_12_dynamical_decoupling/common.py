"""L7-12 shared data: an idle Bell pair, slow frequency noise, and dynamical decoupling (DD).

Each qubit has an unknown but constant frequency offset delta_q (quasi-static noise, different every run,
Gaussian with spread SIGMA). Idling for time t adds RZ(delta_q t) on qubit q. The Bell state
(|00> + |11>)/sqrt(2) then picks up the relative phase phi = (delta_0 + delta_1) t, and the fidelity
cos^2(phi/2) averaged over the noise is
    no DD:  F(t) = (1 + exp(-SIGMA^2 t^2)) / 2
DD (CPMG-2 on both qubits): idle t/4, X X, idle t/2, X X, idle t/4. The X pulses swap |00> and |11> for the
middle half, so the phases of the two halves cancel exactly:  F(t) = 1 for any constant offsets.
Fidelity is read by undoing the Bell preparation (CNOT, H) and measuring P(00).
Noise average: Gauss-Hermite quadrature with 7 points per qubit (49 offset pairs), exact enough here.
"""
import numpy as np
from numpy.polynomial.hermite_e import hermegauss

SIGMA = 2 * np.pi * 0.01                       # rad per microsecond (a 10 kHz spread)
TIMES = (0.0, 5.0, 10.0, 15.0, 20.0, 30.0)     # microseconds
_x, _w = hermegauss(7)
OFFSETS = [(SIGMA * a, SIGMA * b, wa * wb / _w.sum() ** 2) for a, wa in zip(_x, _w) for b, wb in zip(_x, _w)]


def segments(t: float, dd: bool):
    """Idle segments; X X pulses go between them."""
    return [t / 4, t / 2, t / 4] if dd else [t]


def average(fidelity, t: float, dd: bool) -> float:
    """Noise-averaged fidelity; fidelity(t, d0, d1, dd) comes from a framework."""
    return float(sum(w * fidelity(t, d0, d1, dd) for d0, d1, w in OFFSETS))


def model_free(t: float) -> float:
    return float((1 + np.exp(-SIGMA ** 2 * t ** 2)) / 2)


def model_free_one_qubit_noise(t: float) -> float:
    """If only ONE qubit's phase is left over (variance SIGMA^2 t^2 instead of 2 SIGMA^2 t^2)."""
    return float((1 + np.exp(-SIGMA ** 2 * t ** 2 / 2)) / 2)

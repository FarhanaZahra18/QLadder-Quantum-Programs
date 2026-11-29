"""L9-13 shared data: phase sensing with N qubits, standard quantum limit vs Heisenberg limit.

Every qubit picks up the same phase: RZ(phi) on each.
  product probe: N independent Ramsey qubits, H - RZ(phi) - H each.  Fisher information N  ->  dphi = 1/sqrt(N)
  GHZ probe:     H, CNOT chain -> (|0...0> + |1...1>)/sqrt 2; the phase adds up to N phi between the two
                 branches; undo the chain, H, read q0: P(q0 = 0) = cos^2(N phi / 2).
                 Fisher information N^2  ->  dphi = 1/N  (Heisenberg limit), with an N-times faster fringe.
Quantum Fisher information of a pure state psi(phi): F_Q = 4 (<d psi|d psi> - |<psi|d psi>|^2).
Classical Fisher information of a readout with outcome probabilities p_k(phi): F_C = sum (d p_k / d phi)^2 / p_k.
"""
import numpy as np

N_VALUES = (1, 2, 3, 4)
PHI = 0.3                                                         # operating point
H_STEP = 1e-5
PHIS = tuple(float(p) for p in np.linspace(0, np.pi, 13))


def qfi(state_fn, phi=PHI, h=H_STEP) -> float:
    """state_fn(phi) -> state vector. Central differences."""
    psi = state_fn(phi)
    d = (state_fn(phi + h) - state_fn(phi - h)) / (2 * h)
    return float(4 * (np.vdot(d, d).real - abs(np.vdot(psi, d)) ** 2))


def cfi(prob_fn, phi=PHI, h=H_STEP) -> float:
    """prob_fn(phi) -> outcome probabilities."""
    p = np.asarray(prob_fn(phi))
    dp = (np.asarray(prob_fn(phi + h)) - np.asarray(prob_fn(phi - h))) / (2 * h)
    keep = p > 1e-12
    return float(np.sum(dp[keep] ** 2 / p[keep]))


def ghz_fringe(n, phi) -> float:
    return float(np.cos(n * phi / 2) ** 2)

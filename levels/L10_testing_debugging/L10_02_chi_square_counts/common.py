"""L10-02 shared data: a chi-square goodness-of-fit test for measurement counts.

    chi2 = sum over outcomes with expected count E > 0 of (O - E)^2 / E
    degrees of freedom = (number of such outcomes) - 1      (the counts must add up to the shots)
    p-value = P(chi2_dof >= chi2)                            -> reject the program if p < ALPHA
An outcome with E = 0 that does appear is an immediate rejection (p = 0).
If the program is correct, p-values are uniform on [0, 1]: the test rejects about a fraction ALPHA of runs
(false alarms, by design). Power: the fraction of runs in which a wrong program is rejected.
"""
import numpy as np

SHOTS = 4000
ALPHA = 0.01
SEEDS = tuple(range(200))
OUTCOMES = ("00", "01", "10", "11")
VARIANTS = {
    "correct": [("ry", 1.0, 0), ("ry", 0.6, 1), ("cx", 0, 1)],
    "slightly_off": [("ry", 1.0, 0), ("ry", 0.64, 1), ("cx", 0, 1)],     # angle error 0.04
    "missing_cx": [("ry", 1.0, 0), ("ry", 0.6, 1)],
    "bell": [("h", 0), ("cx", 0, 1)],                                     # only 2 possible outcomes
}


def ry(t):
    return np.array([[np.cos(t / 2), -np.sin(t / 2)], [np.sin(t / 2), np.cos(t / 2)]])


def expected_probs(variant) -> dict:
    """Exact outcome probabilities, computed here with plain NumPy (q0-first)."""
    psi = np.array([1, 0, 0, 0], dtype=complex)
    cx = np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 1], [0, 0, 1, 0]])
    h = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
    for op in VARIANTS[variant]:
        if op[0] == "cx":
            psi = cx @ psi
        else:
            g = ry(op[1]) if op[0] == "ry" else h
            q = op[-1]
            psi = (np.kron(g, np.eye(2)) if q == 0 else np.kron(np.eye(2), g)) @ psi
    return {o: float(abs(a) ** 2) for o, a in zip(OUTCOMES, psi)}

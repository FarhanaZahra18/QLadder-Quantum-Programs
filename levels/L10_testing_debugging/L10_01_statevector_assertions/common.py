"""L10-01 shared data: assertions for quantum programs, exact on the simulator, statistical on counts.

Program under test: RY(THETA) on q0, CNOT 0 -> 1  ->  cos(THETA/2)|00> + sin(THETA/2)|11>.
Variants of it, to see which assertion notices what:
    correct         the program as intended
    global_phase    correct, then X Z X Z on q0 (= -I): same physical state, amplitudes times -1
    relative_phase  correct, then Z on q0: cos|00> - sin|11>, same probabilities, different state
    missing_cx      the CNOT is forgotten: cos|00> + sin|10>
Assertion rules:
    states:  equal up to a global phase  <=>  |<expected|actual>| = 1
    counts:  each outcome within Z_LIMIT binomial standard deviations of shots * p  (never exact equality:
             sampled counts fluctuate even when the program is right)
"""
import numpy as np

THETA = 1.2
SHOTS = 1000
SEEDS = tuple(range(20))
Z_LIMIT = 5.0
OUTCOMES = ("00", "01", "10", "11")                                # q0 first
VARIANTS = {
    "correct": [("ry", THETA, 0), ("cx", 0, 1)],
    "global_phase": [("ry", THETA, 0), ("cx", 0, 1), ("x", 0), ("z", 0), ("x", 0), ("z", 0)],
    "relative_phase": [("ry", THETA, 0), ("cx", 0, 1), ("z", 0)],
    "missing_cx": [("ry", THETA, 0)],
    "basis": [("x", 0), ("x", 1)],                                   # |11>: deterministic outcome
}
EXPECTED_STATE = {
    "correct": np.array([np.cos(THETA / 2), 0, 0, np.sin(THETA / 2)]),
    "basis": np.array([0, 0, 0, 1.0]),
}


def probabilities(state) -> dict:
    return {o: float(abs(a) ** 2) for o, a in zip(OUTCOMES, state)}

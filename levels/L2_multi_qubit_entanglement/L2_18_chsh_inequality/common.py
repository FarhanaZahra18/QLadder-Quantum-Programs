"""CHSH helpers shared by all three frameworks (plain Python + NumPy)."""
import itertools

import numpy as np

# Optimal angles (X-Z plane, 0 = Z): Alice a, a'; Bob b, b'
OPTIMAL = {"a": 0.0, "a2": np.pi / 2, "b": np.pi / 4, "b2": 3 * np.pi / 4}


def chsh(E, angles=OPTIMAL) -> float:
    """S = E(a,b) - E(a,b') + E(a',b) + E(a',b'),  E = correlation function E(alice_angle, bob_angle)."""
    a, a2, b, b2 = angles["a"], angles["a2"], angles["b"], angles["b2"]
    return E(a, b) - E(a, b2) + E(a2, b) + E(a2, b2)


def best_classical_s() -> int:
    """Try every deterministic local strategy: Alice answers +-1 for each of her 2 settings, Bob too.
    16 strategies in total; none beats S = 2 (and shared randomness only averages over these)."""
    best = 0
    for A0, A1, B0, B1 in itertools.product([1, -1], repeat=4):
        best = max(best, abs(A0 * B0 - A0 * B1 + A1 * B0 + A1 * B1))
    return best


def angles_for(theta: float) -> dict:
    """The standard one-parameter family: a = 0, b = theta, a' = 2 theta, b' = 3 theta. S = 3cos(theta) - cos(3 theta)."""
    return {"a": 0.0, "b": theta, "a2": 2 * theta, "b2": 3 * theta}

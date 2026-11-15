"""E91 protocol logic, shared by all three frameworks (plain Python + NumPy).

Measurement directions are angles in the X-Z plane of the Bloch sphere (0 = Z, pi/2 = X).
For |Phi+>, the correlation of Alice at angle a and Bob at angle b is E(a, b) = cos(a - b).
"""
import numpy as np

ALICE = [0.0, np.pi / 4, np.pi / 2]              # a1, a2, a3
BOB = [np.pi / 4, np.pi / 2, 3 * np.pi / 4]      # b1, b2, b3
KEY_PAIRS = [(1, 0), (2, 1)]                     # same angle (pi/4, pi/4) and (pi/2, pi/2): perfectly correlated
CHSH_PAIRS = [(0, 0, +1), (0, 2, -1), (2, 0, +1), (2, 2, +1)]   # S = E(a1,b1) - E(a1,b3) + E(a3,b1) + E(a3,b3)


def run_e91(measure_batch, n: int = 4000, eve: bool = False, seed: int = 11, bob_angles=BOB) -> dict:
    """measure_batch(alice_angle, bob_angle, eve, shots, seed) -> (alice_bits, bob_bits) arrays of 0/1."""
    rng = np.random.default_rng(seed)
    a_choice, b_choice = rng.integers(0, 3, n), rng.integers(0, 3, n)
    a_bits, b_bits = np.zeros(n, dtype=int), np.zeros(n, dtype=int)
    for i in range(3):
        for j in range(3):
            idx = np.where((a_choice == i) & (b_choice == j))[0]
            if len(idx):
                a_bits[idx], b_bits[idx] = measure_batch(ALICE[i], bob_angles[j], eve, len(idx), seed * 100 + 3 * i + j)

    def corr(i, j):  # E = P(same) - P(different), from +-1 outcomes
        idx = (a_choice == i) & (b_choice == j)
        return float(np.mean(np.where(a_bits[idx] == b_bits[idx], 1, -1)))

    s = sum(sign * corr(i, j) for i, j, sign in CHSH_PAIRS)
    key = np.zeros(n, dtype=bool)
    for i, j in KEY_PAIRS:
        key |= (a_choice == i) & (b_choice == j)
    ka, kb = a_bits[key], b_bits[key]
    return {"S": s, "alice_key": ka, "bob_key": kb, "qber": float(np.mean(ka != kb)) if len(ka) else 0.0}

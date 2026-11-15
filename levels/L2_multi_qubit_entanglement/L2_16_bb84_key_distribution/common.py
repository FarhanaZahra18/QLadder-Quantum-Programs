"""BB84 protocol logic, shared by all three frameworks (plain Python + NumPy).

Only the QUANTUM part (prepare -> maybe Eve -> measure) is framework-specific: each version passes
a `measure_batch` function. Random CHOICES (Alice's bits and bases, Bob's and Eve's bases) are
classical coin flips here, done with NumPy.
"""
import numpy as np


def sift_matching_bases(alice_bases: np.ndarray, bob_bases: np.ndarray) -> np.ndarray:
    """Keep only rounds where Alice and Bob happened to use the same basis."""
    return alice_bases == bob_bases


def run_bb84(measure_batch, n: int = 2000, eve: bool = False, seed: int = 7, sift=sift_matching_bases) -> dict:
    """measure_batch(bit, a_basis, e_basis_or_None, b_basis, shots, seed) -> array of Bob's results."""
    rng = np.random.default_rng(seed)
    a_bits = rng.integers(0, 2, n)
    a_bases = rng.integers(0, 2, n)            # 0 = Z basis, 1 = X basis
    b_bases = rng.integers(0, 2, n)
    e_bases = rng.integers(0, 2, n)
    b_bits = np.zeros(n, dtype=int)
    # group identical rounds so each framework runs at most 16 circuits
    for i, cfg in enumerate({(a_bits[k], a_bases[k], e_bases[k] if eve else -1, b_bases[k]) for k in range(n)}):
        bit, ab, eb, bb = cfg
        idx = np.where((a_bits == bit) & (a_bases == ab) & (b_bases == bb) & ((e_bases == eb) if eve else True))[0]
        b_bits[idx] = measure_batch(int(bit), int(ab), None if eb == -1 else int(eb), int(bb), len(idx), seed * 100 + i)
    keep = sift(a_bases, b_bases)
    ka, kb = a_bits[keep], b_bits[keep]
    return {"alice_key": ka, "bob_key": kb, "sift_fraction": keep.mean(),
            "qber": float(np.mean(ka != kb)) if len(ka) else 0.0}

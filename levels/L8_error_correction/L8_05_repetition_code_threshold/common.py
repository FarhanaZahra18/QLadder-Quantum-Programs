"""L8-05 shared data: the repetition code at distance d = 3, 5, 7, its decoder, overhead and threshold.

Encode one bit into d qubits (|0...0> or |1...1>), flip each qubit independently with probability p
(bit-flip channel), measure all qubits, decode by majority vote. The code fails when more than half flip:
    P_L(d, p) = sum over k > d/2 of C(d, k) p^k (1 - p)^(d - k)
For p < 1/2 a longer code is better (P_L falls with d); for p > 1/2 it is worse: the curves for all d cross at
the threshold p = 1/2. Overhead: d physical qubits per logical bit. This protects against bit flips only.
"""
from math import comb

DISTANCES = (3, 5, 7)
PS = (0.01, 0.05, 0.1, 0.2, 0.3, 0.5, 0.6)
THRESHOLD = 0.5


def logical_error_model(d: int, p: float) -> float:
    return sum(comb(d, k) * p ** k * (1 - p) ** (d - k) for k in range(d // 2 + 1, d + 1))


def logical_error_from_distribution(probs, d: int, logical: int, decode) -> float:
    """probs[i] = P(outcome i), q0-first bit order; decode(bits) -> 0 or 1."""
    return float(sum(p for i, p in enumerate(probs)
                     if decode([int(b) for b in format(i, f"0{d}b")]) != logical))


def distance_needed(p: float, target: float) -> int | None:
    """Smallest odd distance whose logical error is below target (None above threshold)."""
    if p >= THRESHOLD:
        return None
    d = 1
    while logical_error_model(d, p) >= target:
        d += 2
    return d

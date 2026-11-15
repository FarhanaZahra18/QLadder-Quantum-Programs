"""L4-07 theory. A = RY(t0) x RY(t1) x RY(t2) prepares a NON-uniform start state A|000>.
a = P(good) in A|000>,  theta_a = asin(sqrt(a)).  After k rounds: P = sin^2((2k + 1) theta_a).
Best k = floor(pi / (4 theta_a)).  Grover is the special case A = H x H x H (here RY(pi/2) on each qubit)."""
import numpy as np

SKEWED = (1.0, 1.4, 0.8)
UNIFORM = (np.pi / 2,) * 3
GOOD_SETS = [["111"], ["110", "011"]]


def start_probs(angles):
    """P(x) for each 3-bit x in A|000> (qubit-0-first)."""
    p1 = [np.sin(t / 2) ** 2 for t in angles]
    out = {}
    for k in range(8):
        x = format(k, "03b")
        out[x] = float(np.prod([p1[i] if b == "1" else 1 - p1[i] for i, b in enumerate(x)]))
    return out


def a_good(angles, good) -> float:
    sp = start_probs(angles)
    return sum(sp[g] for g in good)


def theta_a(angles, good) -> float:
    return float(np.arcsin(np.sqrt(a_good(angles, good))))


def p_theory(angles, good, k: int) -> float:
    return float(np.sin((2 * k + 1) * theta_a(angles, good)) ** 2)


def optimal_k(angles, good) -> int:
    return int(np.floor(np.pi / (4 * theta_a(angles, good))))

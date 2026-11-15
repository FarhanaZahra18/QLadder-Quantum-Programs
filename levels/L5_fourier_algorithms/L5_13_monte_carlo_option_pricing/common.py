"""L5-13 shared data and classical reference for Monte Carlo option pricing with amplitude estimation.

Toy European call: the price at expiry S takes 8 values with probabilities P, strike K, payoff max(0, S - K).
Qubits (q0 first): q0 q1 q2 price index i (q0 = most significant), q3 objective.
A = (payoff rotation) (distribution loading):
    sum_i sqrt(p_i)|i> [ sqrt(1 - f_i)|0> + sqrt(f_i)|1> ],   f_i = payoff_i / F_MAX
so a = P(objective = 1) = E[payoff] / F_MAX, and the option value is a * F_MAX (no discounting in this toy).
Amplitude estimation without phase estimation (maximum-likelihood AE, Suzuki et al. 2020): measure the
objective after Q^k A for k in SCHEDULE, where P_k = sin^2((2k + 1) theta_a), then fit theta_a.
"""
import numpy as np

N_PRICE = 3
PRICES = 1.0 + 0.5 * np.arange(2 ** N_PRICE)              # 1.0, 1.5, ..., 4.5
WEIGHTS = np.array([1, 4, 8, 10, 9, 6, 3, 1], dtype=float) # bell-shaped, not yet normalised
PROBS = WEIGHTS / WEIGHTS.sum()
UNIFORM = np.full(2 ** N_PRICE, 1 / 2 ** N_PRICE)
STRIKE = 3.0
SCHEDULE = [0, 1, 2, 4]
SHOTS = 200


def payoff(prices=PRICES, strike=STRIKE) -> np.ndarray:
    return np.maximum(0.0, prices - strike)


F_MAX = float(payoff().max())                               # 1.5
F = payoff() / F_MAX


def exact_a(probs=PROBS) -> float:
    return float(np.dot(probs, F))


def exact_price(probs=PROBS) -> float:
    return float(np.dot(probs, payoff()))


def loader_angles(probs):
    """Binary-tree loading: list of (prefix bits, RY angle on the next qubit)."""
    out = []
    for level in range(N_PRICE):
        width = 2 ** (N_PRICE - level)
        for pre in range(2 ** level):
            block = probs[pre * width:(pre + 1) * width]
            total, upper = block.sum(), block[width // 2:].sum()
            ratio = 0.0 if total <= 0 else upper / total
            prefix = format(pre, f"0{level}b") if level else ""
            out.append((prefix, 2 * np.arcsin(np.sqrt(ratio))))
    return out


def payoff_angles():
    return [(i, 2 * np.arcsin(np.sqrt(F[i]))) for i in range(2 ** N_PRICE) if F[i] > 0]


def counts_from_probs(p_good):
    """Deterministic 'shots': round(SHOTS * P_k) for each k, so all frameworks get the same data."""
    return [int(round(SHOTS * p)) for p in p_good]


def mlae(hits, schedule=SCHEDULE, shots=SHOTS) -> float:
    """Maximum-likelihood estimate of a from hit counts."""
    th = np.linspace(1e-6, np.pi / 2 - 1e-6, 200001)
    ll = np.zeros_like(th)
    for k, h in zip(schedule, hits):
        s2 = np.clip(np.sin((2 * k + 1) * th) ** 2, 1e-15, 1 - 1e-15)
        ll += h * np.log(s2) + (shots - h) * np.log(1 - s2)
    return float(np.sin(th[np.argmax(ll)]) ** 2)

"""L6-13 shared settings and training loop for a small quantum GAN.

Generator (q0, q1): RY RY, CNOT, RY RY with 4 angles t  ->  Born distribution p_G(x) over x = 00, 01, 10, 11.
Discriminator (q2): for each x, RY(phi_x) on q2 controlled on (q0, q1) = x, so D(x) = P(q2 = 1 | x) = sin^2(phi_x / 2).
Run on the generator's output, P(q2 = 1) = sum_x p_G(x) D(x): the "fake" score.
Target ("real data") distribution P_REAL = [0.1, 0.4, 0.4, 0.1].
Each step:  discriminator ascends   sum_x P_REAL(x) log D(x) + p_G(x) log(1 - D(x))
            generator ascends       sum_x p_G(x) log D(x)        (non-saturating GAN loss)
Gradients by parameter shift (generator probabilities, and D(x) for each phi_x).
At the end D(x) = 1/2 everywhere and p_G = P_REAL (the GAN equilibrium).
"""
import numpy as np

P_REAL = np.array([0.1, 0.4, 0.4, 0.1])
T0 = np.array([0.1, 0.2, 0.3, 0.4])
PHI0 = np.full(4, np.pi / 2)                    # D = 1/2 everywhere at the start
LR_G, LR_D, STEPS = 0.3, 1.0, 100
SHIFT = np.pi / 2
OUTCOMES = ["00", "01", "10", "11"]


def kl(p) -> float:
    return float(np.sum(P_REAL * np.log(P_REAL / np.maximum(p, 1e-12))))


def shift_grad(f, t) -> np.ndarray:
    """Parameter-shift gradient of a vector-valued f (rows: parameters)."""
    t = np.asarray(t, dtype=float)
    return np.array([(f(t + SHIFT * e) - f(t - SHIFT * e)) / 2 for e in np.eye(len(t))])


def discriminator_step(phi, p_gen, d_fn):
    """d_fn(phi) -> D(x) for the 4 outcomes. Each D(x) depends only on phi_x, so the gradient is diagonal."""
    d = d_fn(phi)
    dd = np.diag(shift_grad(d_fn, phi))
    grad = P_REAL * dd / d - p_gen * dd / (1 - d)
    return phi + LR_D * grad


def train(gen_probs, d_fn, generator_step, t0=T0, phi0=PHI0, steps=STEPS):
    """Returns (t, phi, history of (KL(P_REAL || p_G), real score - fake score))."""
    t, phi, hist = np.array(t0, dtype=float), np.array(phi0, dtype=float), []
    for _ in range(steps):
        phi = discriminator_step(phi, gen_probs(t), d_fn)
        t = generator_step(t, d_fn(phi))
        p, d = gen_probs(t), d_fn(phi)
        hist.append((kl(p), float(np.dot(P_REAL, d) - np.dot(p, d))))
    return t, phi, hist

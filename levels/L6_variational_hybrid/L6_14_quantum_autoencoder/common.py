"""L6-14 shared data, training loop and classical reference for a quantum autoencoder.

Input family (q0, q1):  |psi(a)> = cos(a)|00> + sin(a)|11>  (prepared by RY(2a) on q0, CNOT q0 -> q1).
These states only use a 2-dimensional subspace, so 1 qubit is enough to store them.
Encoder U(t) on (q0, q1): RY RY, CNOT, RY RY. Goal: U|psi(a)> = |latent>_q0 |0>_q1 for every a.
    q1 is the "trash" qubit: training maximises P(q1 = 0) averaged over the training states.
Decoder: U^dagger on (q0, q2), where q2 is a FRESH qubit in |0>, i.e. the trash is reset before decoding.
    The reconstruction is read on (q0, q2) and compared with |psi(a)> (fidelity of the reduced state).
"""
import numpy as np

TRAIN_A = np.array([0.2, 0.7, 1.1, 1.6, 2.3])
TEST_A = np.array([0.45, 1.35, 2.0, 2.9])
T0 = np.array([0.5, -0.4, 0.8, 0.3])
LR, STEPS = 0.4, 60
SHIFT = np.pi / 2


def psi(a) -> np.ndarray:
    return np.array([np.cos(a), 0, 0, np.sin(a)])


def reduced_fidelity(state3, target2, keep=(0, 2)) -> float:
    """state3: 3-qubit state (q0 first). Fidelity of the reduced state on qubits `keep` with target2."""
    s = np.asarray(state3).reshape(2, 2, 2)
    drop = [q for q in range(3) if q not in keep][0]
    m = np.moveaxis(s, [keep[0], keep[1], drop], [0, 1, 2]).reshape(4, 2)       # rows: kept qubits
    rho = m @ m.conj().T
    return float(np.real(np.vdot(target2, rho @ target2)))


def train(trash_p0, t0=T0, lr=LR, steps=STEPS):
    """trash_p0(t, a) -> P(q1 = 0) after encoding. Maximise the mean over TRAIN_A. Returns (t, history)."""
    def cost(t):
        return 1.0 - float(np.mean([trash_p0(t, a) for a in TRAIN_A]))

    t, hist = np.array(t0, dtype=float), []
    for _ in range(steps):
        hist.append(cost(t))
        g = np.array([(cost(t + SHIFT * e) - cost(t - SHIFT * e)) / 2 for e in np.eye(len(t))])
        t = t - lr * g
    hist.append(cost(t))
    return t, hist

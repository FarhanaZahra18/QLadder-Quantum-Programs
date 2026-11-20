"""L7-11 shared data: the 24 one-qubit Cliffords, random sequences, the noise model and the decay fit.

Randomised benchmarking (RB):
    1. apply m random Cliffords C1 ... Cm
    2. apply the ONE Clifford that undoes them all: C_rec = (Cm ... C1)^-1
    3. measure: without noise the qubit is back in |0> every time
With noise the survival P(0) decays as  A p^m + B. Averaging over random sequences turns any gate noise
into depolarising noise, so p measures the AVERAGE error per Clifford:  r = (1 - p) (d - 1) / d,  d = 2.
Noise model here: depolarising with strength LAM after every Clifford, rho -> (1 - LAM) rho + LAM I/2.
Then P(0) = 1/2 + 1/2 (1 - LAM)^(m + 1)  (m random Cliffords + the recovery), so p = 1 - LAM, r = LAM / 2.
"""
import numpy as np

H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
S = np.diag([1, 1j])
I2 = np.eye(2)
X = np.array([[0, 1], [1, 0]])
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1])
GATES = {"h": H, "s": S}
LAM = 0.02
LENGTHS = (1, 2, 5, 10, 25, 50, 100)
SEEDS = range(5)


def word_matrix(word: str) -> np.ndarray:
    """Matrix of a gate word, applied left to right ("hs" = H first, then S)."""
    u = I2.astype(complex)
    for g in word:
        u = GATES[g] @ u
    return u


def same_up_to_phase(u, v) -> bool:
    return bool(np.isclose(abs(np.trace(u.conj().T @ v)), 2.0))


def _build():
    """Breadth-first search over H/S words: the shortest word for each of the 24 Cliffords (up to phase)."""
    words, frontier = [""], [""]
    while frontier:
        nxt = []
        for w in frontier:
            for g in "hs":
                cand = w + g
                if not any(same_up_to_phase(word_matrix(cand), word_matrix(k)) for k in words):
                    words.append(cand)
                    nxt.append(cand)
        frontier = nxt
    return words


CLIFFORDS = _build()


def index_of(u) -> int:
    for i, w in enumerate(CLIFFORDS):
        if same_up_to_phase(u, word_matrix(w)):
            return i
    raise ValueError("not a Clifford")


def random_sequence(m: int, seed: int) -> list:
    return np.random.default_rng(1000 * m + seed).integers(0, len(CLIFFORDS), m).tolist()


def depol_kraus(lam=LAM):
    return [np.sqrt(1 - 3 * lam / 4) * I2, np.sqrt(lam / 4) * X, np.sqrt(lam / 4) * Y, np.sqrt(lam / 4) * Z]


def survival_model(m, lam=LAM) -> float:
    return float(0.5 + 0.5 * (1 - lam) ** (m + 1))


def fit_decay(ms, ps):
    """Fit P = A p^m + B. For each B on a grid, log(P - B) is a straight line in m; keep the best B."""
    ms, ps = np.asarray(ms, float), np.asarray(ps, float)
    best = None
    for b in np.linspace(0.3, min(ps.min(), 0.7) - 1e-4, 400):
        slope, icpt = np.polyfit(ms, np.log(ps - b), 1)
        resid = np.sum((np.exp(icpt) * np.exp(slope * ms) + b - ps) ** 2)
        if best is None or resid < best[0]:
            best = (resid, float(np.exp(icpt)), float(np.exp(slope)), float(b))
    return best[1:]


def error_per_clifford(p: float) -> float:
    return (1 - p) / 2

"""L7-01 shared helpers and classical reference for pure vs mixed states.

One qubit described by its density matrix rho (2 x 2):
    valid         rho = rho^dagger, Tr(rho) = 1, eigenvalues >= 0
    purity        Tr(rho^2):  1 for a pure state, 1/2 for the maximally mixed state I/2
    Bloch vector  r = (Tr rho X, Tr rho Y, Tr rho Z);  |r| = 1 pure, |r| < 1 mixed;  purity = (1 + |r|^2) / 2
    entropy       S = -sum lambda log2 lambda;  0 pure, 1 maximally mixed
Three ways to get rho here:
    pure      RY(theta) then P(phi) on |0>
    mixture   p |a><a| + (1 - p) |b><b|   (a classical coin chooses which pure state was prepared)
    reduced   RY(theta) on q0, CNOT(q0 -> q1), then trace out q1 (q0 is entangled, so on its own it is mixed)
"""
import numpy as np

X = np.array([[0, 1], [1, 0]])
Y = np.array([[0, -1j], [1j, 0]])
Z = np.diag([1, -1])
PURE_CASES = [(0.0, 0.0), (np.pi / 2, 0.0), (1.1, 0.7), (np.pi, 0.3)]
MIXTURES = [(0.5, (0.0, 0.0), (np.pi, 0.0)),            # |0>, |1> 50/50: maximally mixed
            (0.5, (0.0, 0.0), (np.pi / 2, 0.0)),        # |0>, |+> 50/50
            (0.3, (0.0, 0.0), (np.pi / 2, 0.0)),
            (0.8, (1.1, 0.7), (2.0, -1.2))]
REDUCED_THETAS = [0.0, np.pi / 3, np.pi / 2, 2.4]


def ket(theta, phi) -> np.ndarray:
    return np.array([np.cos(theta / 2), np.exp(1j * phi) * np.sin(theta / 2)])


def classical_pure(theta, phi) -> np.ndarray:
    k = ket(theta, phi)
    return np.outer(k, k.conj())


def classical_mixture(p, a, b) -> np.ndarray:
    return p * classical_pure(*a) + (1 - p) * classical_pure(*b)


def classical_reduced(theta) -> np.ndarray:
    return np.diag([np.cos(theta / 2) ** 2, np.sin(theta / 2) ** 2]).astype(complex)


def trace(rho) -> float:
    return float(np.real(np.trace(rho)))


def purity(rho) -> float:
    return float(np.real(np.trace(rho @ rho)))


def bloch(rho) -> np.ndarray:
    return np.real([np.trace(rho @ P) for P in (X, Y, Z)])


def entropy(rho) -> float:
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-12]
    return max(0.0, float(-np.sum(w * np.log2(w))))


def is_valid(rho) -> bool:
    return bool(np.allclose(rho, rho.conj().T) and abs(trace(rho) - 1) < 1e-9 and np.linalg.eigvalsh(rho).min() > -1e-9)


def summary(rho) -> str:
    r = bloch(rho)
    return (f"Tr {trace(rho):.3f} | purity {purity(rho):.3f} | |r| {np.linalg.norm(r):.3f} | "
            f"S {entropy(rho):.3f} | valid {is_valid(rho)}")

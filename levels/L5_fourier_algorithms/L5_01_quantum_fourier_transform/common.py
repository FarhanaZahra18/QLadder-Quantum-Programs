"""L5-01 reference: the discrete Fourier transform (DFT) matrix, qubit-0-first (q0 = most significant bit).
QFT|x> = (1/sqrt N) sum_k  e^{2 pi i x k / N} |k>."""
import numpy as np

N_QUBITS = 3


def dft(n: int = N_QUBITS):
    N = 2 ** n
    w = np.exp(2j * np.pi / N)
    return np.array([[w ** (x * k) for x in range(N)] for k in range(N)]) / np.sqrt(N)


def periodic_state(r: int, n: int = N_QUBITS):
    """Equal superposition of x = 0, r, 2r, ... (r must divide 2^n)."""
    N = 2 ** n
    v = np.zeros(N)
    v[::r] = 1
    return v / np.linalg.norm(v)

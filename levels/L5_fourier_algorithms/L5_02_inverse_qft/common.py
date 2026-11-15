"""L5-02 references (qubit-0-first, q0 = most significant bit).
* dft(): the QFT matrix;  its inverse is dft().conj().T
* phase_state(phi): (1/sqrt N) sum_x e^{2 pi i phi x}|x>  (= QFT|m> when phi = m/N).
  Built as H on every qubit, then P(2 pi phi 2^(n-1-j)) on qubit j."""
import numpy as np

N_QUBITS = 3


def dft(n: int = N_QUBITS):
    N = 2 ** n
    w = np.exp(2j * np.pi / N)
    return np.array([[w ** (x * k) for x in range(N)] for k in range(N)]) / np.sqrt(N)


def phase_angles(phi: float, n: int = N_QUBITS):
    return [2 * np.pi * phi * 2 ** (n - 1 - j) for j in range(n)]


def phase_state(phi: float, n: int = N_QUBITS):
    N = 2 ** n
    return np.exp(2j * np.pi * phi * np.arange(N)) / np.sqrt(N)

"""L8-08 shared data: readout error mitigation on 2 qubits, full versus tensored calibration.

Readout model (classical, applied to the true outcome probabilities, q0-first order 00, 01, 10, 11):
    each qubit q:  P(read 1 | 0) = P01[q],  P(read 0 | 1) = P10[q]          (asymmetric, as on real devices)
    crosstalk:     when the true state is 11, q1 is read as 0 with extra probability CROSS
Mitigation:
    full       prepare all 4 basis states -> 4 x 4 calibration matrix A (column = prepared state); p = A^-1 q
    tensored   prepare only 00 and 11 -> one 2 x 2 matrix per qubit; A = A_q0 (x) A_q1   (2 circuits for any n)
The full method captures crosstalk; the tensored one assumes the qubits are read independently.
Inverting can give small negative "probabilities"; `project` clips them and renormalises.
"""
import numpy as np

BASIS = ("00", "01", "10", "11")
P01 = (0.02, 0.03)
P10 = (0.06, 0.08)
CROSS = 0.04


def qubit_matrix(p01, p10) -> np.ndarray:
    return np.array([[1 - p01, p10], [p01, 1 - p10]])


def readout_matrix(p01=P01, p10=P10, cross=CROSS) -> np.ndarray:
    m = np.kron(qubit_matrix(p01[0], p10[0]), qubit_matrix(p01[1], p10[1]))
    c = np.eye(4)
    c[3, 3], c[2, 3] = 1 - cross, cross                           # true 11 read (before the bit flips) as 10
    return m @ c


def measure(p_true, **noise) -> np.ndarray:
    return readout_matrix(**noise) @ np.asarray(p_true, float)


def project(p) -> np.ndarray:
    p = np.clip(p, 0, None)
    return p / p.sum()


def zz(p) -> float:
    return float(p[0] - p[1] - p[2] + p[3])


def marginal(p, qubit) -> np.ndarray:
    p = np.asarray(p).reshape(2, 2)
    return p.sum(axis=1) if qubit == 0 else p.sum(axis=0)

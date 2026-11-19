"""L7-05 shared settings and classical reference for readout error and its mitigation.

Readout error on each qubit:  P(read 1 | true 0) = P01 = 0.02,   P(read 0 | true 1) = P10 = 0.08
(on real devices 1 -> 0 is usually more likely, because |1> can decay during the measurement).
Modelled as a channel just before an ideal measurement, with Kraus operators
    K0 = diag(sqrt(1 - P01), sqrt(1 - P10)),  K1 = sqrt(P10) |0><1|,  K2 = sqrt(P01) |1><0|
so the measured distribution is p_noisy = (M x M) p_ideal with M = [[1 - P01, P10], [P01, 1 - P10]].
Mitigation: prepare each basis state |00>, |01>, |10>, |11>, measure -> calibration matrix A (column = prepared
state), then p_mitigated = A^-1 p_noisy.
Bitstrings and qubits q0 first.
"""
import numpy as np

P01, P10 = 0.02, 0.08
BASIS = ["00", "01", "10", "11"]


def confusion(p01=P01, p10=P10) -> np.ndarray:
    m = np.array([[1 - p01, p10], [p01, 1 - p10]])
    return np.kron(m, m)


IDEAL = {"bell": np.array([0.5, 0, 0, 0.5]), "01": np.array([0, 1.0, 0, 0]),
         "ry": np.array([np.cos(0.6) ** 2 * np.cos(0.4) ** 2, np.cos(0.6) ** 2 * np.sin(0.4) ** 2,
                         np.sin(0.6) ** 2 * np.cos(0.4) ** 2, np.sin(0.6) ** 2 * np.sin(0.4) ** 2])}


def mitigate(calibration: np.ndarray, noisy: np.ndarray) -> np.ndarray:
    return np.linalg.solve(calibration, noisy) + 0.0

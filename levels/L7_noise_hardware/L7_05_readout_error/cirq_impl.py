"""L7-05 Readout error and mitigation (Cirq). Same readout channel (cirq.KrausChannel on each qubit just before
measuring, validate=True), calibration matrix and mitigation as qiskit_impl.py.
(Cirq also has cirq.TensoredConfusionMatrices for mitigation from sampled data; not used here.)
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def readout_kraus(p01=common.P01, p10=common.P10):
    return [np.diag([np.sqrt(1 - p01), np.sqrt(1 - p10)]),
            np.array([[0, np.sqrt(p10)], [0, 0]]),            # true 1 read as 0
            np.array([[0, 0], [np.sqrt(p01), 0]])]            # true 0 read as 1


def prepare(name: str):
    if name == "bell":
        return [cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1])]
    if name == "ry":
        return [cirq.ry(1.2).on(Q[0]), cirq.ry(0.8).on(Q[1])]
    return [cirq.X(Q[q]) for q, b in enumerate(name) if b == "1"]


def _probs(ops) -> np.ndarray:
    rho = SIM.simulate(cirq.Circuit(ops + [cirq.I(q) for q in Q]), qubit_order=Q).final_density_matrix
    return np.real(np.diag(rho))


def measured_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    channel = cirq.KrausChannel(readout_kraus(p01, p10), validate=True)
    return _probs(prepare(name) + [channel.on(q) for q in Q])


def ideal_probs(name: str) -> np.ndarray:
    return _probs(prepare(name))


def calibration_matrix(p01=common.P01, p10=common.P10) -> np.ndarray:
    return np.column_stack([measured_probs(b, p01, p10) for b in common.BASIS])


def mitigated_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    return common.mitigate(calibration_matrix(p01, p10), measured_probs(name, p01, p10))


if __name__ == "__main__":
    np.set_printoptions(suppress=True)
    print(cirq.Circuit(prepare("bell")))
    for name in common.IDEAL:
        print(f"{name:5} measured {np.round(measured_probs(name), 4)} -> mitigated {np.round(mitigated_probs(name), 4)}")

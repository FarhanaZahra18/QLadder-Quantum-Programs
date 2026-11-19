"""L7-05 Readout error and mitigation (Qiskit).

Add an asymmetric readout error (read 0 -> 1 with 2 %, 1 -> 0 with 8 %) just before measuring, see how it
distorts a Bell state, then remove it: measure the 4 basis states to build a calibration matrix A and
apply A^-1 to the noisy probabilities.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus

_spec = importlib.util.spec_from_file_location("l7_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def readout_kraus(p01=common.P01, p10=common.P10):
    return [np.diag([np.sqrt(1 - p01), np.sqrt(1 - p10)]),
            np.array([[0, np.sqrt(p10)], [0, 0]]),            # true 1 read as 0
            np.array([[0, 0], [np.sqrt(p01), 0]])]            # true 0 read as 1


def prepare(name: str) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if name == "bell":
        qc.h(0)
        qc.cx(0, 1)
    elif name == "ry":
        qc.ry(1.2, 0)
        qc.ry(0.8, 1)
    else:                                                      # a basis state such as "01"
        for q, b in enumerate(name):
            if b == "1":
                qc.x(q)
    return qc


def build_circuit():
    return prepare("bell")


def measured_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    """Probabilities that a noisy readout reports (q0-first order)."""
    rho = DensityMatrix.from_instruction(prepare(name))
    k = Kraus(readout_kraus(p01, p10))
    rho = rho.evolve(k, qargs=[0]).evolve(k, qargs=[1])
    return rho.reverse_qargs().probabilities()


def ideal_probs(name: str) -> np.ndarray:
    return DensityMatrix.from_instruction(prepare(name)).reverse_qargs().probabilities()


def calibration_matrix(p01=common.P01, p10=common.P10) -> np.ndarray:
    return np.column_stack([measured_probs(b, p01, p10) for b in common.BASIS])


def mitigated_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    return common.mitigate(calibration_matrix(p01, p10), measured_probs(name, p01, p10))


if __name__ == "__main__":
    np.set_printoptions(suppress=True)
    print(build_circuit().draw())
    print(f"readout error per qubit: P(read 1 | 0) = {common.P01}, P(read 0 | 1) = {common.P10}")
    print("calibration matrix A (column = prepared 00, 01, 10, 11):\n", np.round(calibration_matrix(), 4))
    print("state | ideal                   | measured (noisy)               | mitigated")
    for name in common.IDEAL:
        print(f"{name:5} | {np.round(ideal_probs(name), 3)!s:23} | {np.round(measured_probs(name), 4)!s:30} | "
              f"{np.round(mitigated_probs(name), 4) + 0.0}")

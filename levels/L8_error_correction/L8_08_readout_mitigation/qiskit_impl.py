"""L8-08 Readout error mitigation (Qiskit).

The device's readout error is calibrated by preparing known basis states. Full calibration (all 4 states)
gives the whole 4 x 4 matrix; tensored calibration (00 and 11 only) gives one 2 x 2 matrix per qubit.
Test states: the Bell state and RY(1.2) RY(0.8) (as in L7-05). Ideal probabilities from Statevector.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l8_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def prepare(name: str) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    if name == "bell":
        qc.h(0)
        qc.cx(0, 1)
    elif name == "ry":
        qc.ry(1.2, 0)
        qc.ry(0.8, 1)
    else:
        for q, b in enumerate(name):
            if b == "1":
                qc.x(q)
    return qc


def build_circuit() -> QuantumCircuit:
    return prepare("bell")


def true_probs(name: str) -> np.ndarray:
    return Statevector(prepare(name)).reverse_qargs().probabilities()


def full_calibration(**noise) -> np.ndarray:
    return np.column_stack([common.measure(true_probs(b), **noise) for b in common.BASIS])


def tensored_calibration(**noise) -> np.ndarray:
    zero, one = common.measure(true_probs("00"), **noise), common.measure(true_probs("11"), **noise)
    mats = [np.column_stack([common.marginal(zero, q), common.marginal(one, q)]) for q in (0, 1)]
    return np.kron(mats[0], mats[1])


def mitigate(A: np.ndarray, measured) -> np.ndarray:
    return np.linalg.solve(A, measured)                         # p = A^-1 q


def report(**noise) -> dict:
    A_full, A_tens = full_calibration(**noise), tensored_calibration(**noise)
    out = {}
    for name in ("bell", "ry"):
        ideal = true_probs(name)
        q = common.measure(ideal, **noise)
        out[name] = {"ideal": ideal, "raw": q, "full": mitigate(A_full, q), "tensored": mitigate(A_tens, q)}
    return out


if __name__ == "__main__":
    np.set_printoptions(precision=4, suppress=True)
    print("readout matrix (column = true state 00, 01, 10, 11):\n", common.readout_matrix())
    for name, r in report().items():
        print(f"{name}: <Z0 Z1> ideal {common.zz(r['ideal']):+.4f} | raw {common.zz(r['raw']):+.4f} | "
              f"full {common.zz(r['full']):+.4f} | tensored {common.zz(r['tensored']):+.4f}")
    r = report(cross=0.0)["bell"]
    print(f"no crosstalk: tensored Bell <Z0 Z1> = {common.zz(r['tensored']):+.4f} (exact)")

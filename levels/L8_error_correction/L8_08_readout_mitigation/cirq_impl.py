"""L8-08 Readout error mitigation (Cirq). Same readout model, calibrations and mitigation as
qiskit_impl.py; ideal probabilities from cirq.Simulator (q0-first). (Cirq also has
cirq.experiments.measure_confusion_matrix for real devices; not used here.)"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)


def prepare(name: str) -> cirq.Circuit:
    if name == "bell":
        ops = [cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1])]
    elif name == "ry":
        ops = [cirq.ry(1.2).on(Q[0]), cirq.ry(0.8).on(Q[1])]
    else:
        ops = [cirq.X(Q[q]) if b == "1" else cirq.I(Q[q]) for q, b in enumerate(name)]
    return cirq.Circuit(ops + [cirq.I(q) for q in Q])


def true_probs(name: str) -> np.ndarray:
    return np.abs(SIM.simulate(prepare(name), qubit_order=Q).final_state_vector) ** 2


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
    print(prepare("bell"))
    for name, r in report().items():
        print(f"{name}: <Z0 Z1> ideal {common.zz(r['ideal']):+.4f} | raw {common.zz(r['raw']):+.4f} | "
              f"full {common.zz(r['full']):+.4f} | tensored {common.zz(r['tensored']):+.4f}")

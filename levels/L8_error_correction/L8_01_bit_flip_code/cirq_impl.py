"""L8-01 Bit-flip code (Cirq). Same encoding, syndrome and correction table as qiskit_impl.py;
corrections with X.controlled_by(..., control_values=...)."""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(5)
SIM = cirq.Simulator(dtype=np.complex128)
TABLE = {"00": None, "10": 0, "11": 1, "01": 2}                  # syndrome (q3, q4) -> data qubit to fix


def _prepare_and_syndrome(theta, flipped) -> list:
    ops = [cirq.ry(theta).on(Q[0]), cirq.CNOT(Q[0], Q[1]), cirq.CNOT(Q[0], Q[2])]
    ops += [cirq.X(Q[q]) for q in flipped]
    ops += [cirq.CNOT(Q[0], Q[3]), cirq.CNOT(Q[1], Q[3]), cirq.CNOT(Q[1], Q[4]), cirq.CNOT(Q[2], Q[4])]
    return ops


def build_circuit(theta=1.2, flipped=(1,)) -> cirq.Circuit:
    ops = _prepare_and_syndrome(theta, flipped)
    for s, target in TABLE.items():
        if target is not None:
            ops.append(cirq.X(Q[target]).controlled_by(Q[3], Q[4], control_values=[int(s[0]), int(s[1])]))
    ops += [cirq.CNOT(Q[0], Q[2]), cirq.CNOT(Q[0], Q[1]), cirq.ry(-theta).on(Q[0])]
    return cirq.Circuit(ops)


def _probs(circuit) -> np.ndarray:
    return np.abs(SIM.simulate(circuit, qubit_order=Q).final_state_vector) ** 2


def syndrome(theta, flipped) -> str:
    p = _probs(cirq.Circuit(_prepare_and_syndrome(theta, flipped))).reshape([2] * 5).sum(axis=(0, 1, 2))
    return format(int(np.argmax(p)), "02b")


def success(theta, flipped) -> float:
    return float(_probs(build_circuit(theta, flipped)).reshape([2] * 5)[0].sum())


if __name__ == "__main__":
    print(build_circuit())
    for err in (None, 0, 1, 2):
        f = [] if err is None else [err]
        print(f"error on {err}: syndrome {syndrome(1.2, f)}, recovered {success(1.2, f):.3f}")
    for p in (0.01, 0.1):
        print(f"p = {p}: logical error {common.logical_error(success, p):.5f} (model {common.logical_error_model(p):.5f})")

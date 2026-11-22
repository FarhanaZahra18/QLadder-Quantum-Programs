"""L8-02 Phase-flip code (Cirq). Same encoding, basis changes, syndrome and correction as qiskit_impl.py."""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(5)
SIM = cirq.Simulator(dtype=np.complex128)
DATA = (0, 1, 2)
TABLE = {"00": None, "10": 0, "11": 1, "01": 2}


def basis_change() -> list:
    return [cirq.H(Q[q]) for q in DATA]                            # |0>,|1> <-> |+>,|->  (Z errors <-> X errors)


def _encode_error_syndrome(theta, flipped) -> list:
    ops = [cirq.ry(theta).on(Q[0]), cirq.CNOT(Q[0], Q[1]), cirq.CNOT(Q[0], Q[2])] + basis_change()
    ops += [cirq.Z(Q[q]) for q in flipped]
    ops += basis_change()
    ops += [cirq.CNOT(Q[0], Q[3]), cirq.CNOT(Q[1], Q[3]), cirq.CNOT(Q[1], Q[4]), cirq.CNOT(Q[2], Q[4])]
    return ops


def build_circuit(theta=1.2, flipped=(1,)) -> cirq.Circuit:
    ops = _encode_error_syndrome(theta, flipped)
    for s, target in TABLE.items():
        if target is not None:
            ops.append(cirq.X(Q[target]).controlled_by(Q[3], Q[4], control_values=[int(s[0]), int(s[1])]))
    ops += basis_change() + basis_change()                       # back to the code basis, then decode
    ops += [cirq.CNOT(Q[0], Q[2]), cirq.CNOT(Q[0], Q[1]), cirq.ry(-theta).on(Q[0])]
    return cirq.Circuit(ops)


def _probs(circuit) -> np.ndarray:
    return np.abs(SIM.simulate(circuit, qubit_order=Q).final_state_vector) ** 2


def syndrome(theta, flipped) -> str:
    p = _probs(cirq.Circuit(_encode_error_syndrome(theta, flipped))).reshape([2] * 5).sum(axis=(0, 1, 2))
    return format(int(np.argmax(p)), "02b")


def success(theta, flipped) -> float:
    return float(_probs(build_circuit(theta, flipped)).reshape([2] * 5)[0].sum())


if __name__ == "__main__":
    for err in (None, 0, 1, 2):
        f = [] if err is None else [err]
        print(f"Z on {err}: syndrome {syndrome(1.2, f)}, recovered " + ", ".join(f"{success(t, f):.3f}" for t in common.THETAS))
    print(f"p = 0.1: logical error {common.logical_error(success, 0.1):.5f} (model {common.logical_error_model(0.1):.5f})")

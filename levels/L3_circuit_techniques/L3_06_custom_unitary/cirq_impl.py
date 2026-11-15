"""L3-06 Custom unitary (Cirq).

cirq.MatrixGate(U).on(q0, q1) reads U qubit-0-first: no reversing.
MatrixGate itself raises ValueError for a non-unitary matrix.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def custom_op(U, qubits, label="U"):
    U = common.require_unitary(U)
    return cirq.MatrixGate(U, name=label).on(*qubits)


def build_circuit(U=common.CV, input_bits: str = "10") -> cirq.Circuit:
    q = cirq.LineQubit.range(int(np.log2(len(U))))
    prep = [cirq.X(q[i]) for i, b in enumerate(input_bits) if b == "1"]
    return cirq.Circuit(*prep, custom_op(U, q, "CV"))


def circuit_matrix(U):
    q = cirq.LineQubit.range(int(np.log2(len(U))))
    return cirq.Circuit(custom_op(U, q)).unitary(qubit_order=q)


def probs(U, input_bits: str):
    q = cirq.LineQubit.range(int(np.log2(len(U))))
    sv = cirq.Simulator().simulate(build_circuit(U, input_bits), qubit_order=q).final_state_vector
    return np.abs(sv) ** 2


if __name__ == "__main__":
    print(build_circuit())
    V = np.asarray(common.SQRT_X)
    print("V @ V == X:", np.allclose(V @ V, [[0, 1], [1, 0]]))
    for name, U in (("CV", common.CV), ("iSWAP", common.ISWAP), ("random", common.random_unitary(2))):
        print(f"{name:6} circuit matrix == U: {np.allclose(circuit_matrix(U), U)}")
    for x in ("00", "01", "10", "11"):
        print(f"CV on |{x}>: probabilities {np.round(probs(common.CV, x), 3)}")
    try:
        custom_op(common.NOT_UNITARY, cirq.LineQubit.range(1))
    except ValueError as e:
        print("non-unitary matrix rejected:", e)

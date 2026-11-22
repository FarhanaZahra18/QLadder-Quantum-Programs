"""L9-06 Mutual information and relative entropy (Cirq).

cirq.DensityMatrixSimulator with cirq.depolarize / cirq.phase_flip, reduced states with cirq.partial_trace.
Cirq has no built-in mutual information; the formula is the same as in qiskit_impl.py.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def build_circuit(name="noisy_bell") -> cirq.Circuit:
    ops = []
    for op in common.STATES[name]:
        if op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[op[2]]))
        elif op[0] == "h":
            ops.append(cirq.H(Q[op[1]]))
        elif op[0] == "cx":
            ops.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
        elif op[0] == "depol":
            ops.append(cirq.depolarize(op[1]).on(Q[op[2]]))
        else:
            ops.append(cirq.phase_flip(op[1]).on(Q[op[2]]))
    return cirq.Circuit(ops)


def density_matrix(name) -> np.ndarray:
    return SIM.simulate(build_circuit(name), qubit_order=Q).final_density_matrix   # q0 leftmost


def reduced(name, keep: int) -> np.ndarray:
    return cirq.partial_trace(density_matrix(name).reshape(2, 2, 2, 2), keep_indices=[keep]).reshape(2, 2)


def mutual_information(name) -> float:
    return common.entropy(reduced(name, 0)) + common.entropy(reduced(name, 1)) - common.entropy(density_matrix(name))


def mi_as_relative_entropy(name) -> float:
    return common.relative_entropy(density_matrix(name), np.kron(reduced(name, 0), reduced(name, 1)))


if __name__ == "__main__":
    for name in common.STATES:
        print(f"{name:<14} I(A:B) {round(mutual_information(name), 4) + 0.0:.4f}   "
              f"classical {round(common.classical_mi(density_matrix(name)), 4) + 0.0:.4f}")

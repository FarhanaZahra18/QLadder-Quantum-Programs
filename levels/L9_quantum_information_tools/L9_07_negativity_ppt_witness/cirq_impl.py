"""L9-07 Negativity, PPT test and entanglement witness (Cirq).

cirq.DensityMatrixSimulator with cirq.depolarize; partial transpose as in qiskit_impl.py; witness from
cirq.PauliString.expectation_from_density_matrix.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)
GATES = {"x": cirq.X, "z": cirq.Z, "h": cirq.H}


def build_circuit(name="werner_0.2") -> cirq.Circuit:
    ops = []
    for op in common.STATES[name]:
        if op[0] in GATES:
            ops.append(GATES[op[0]](Q[op[1]]))
        elif op[0] == "cx":
            ops.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
        elif op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[op[2]]))
        else:
            ops.append(cirq.depolarize(op[1]).on(Q[op[2]]))
    return cirq.Circuit(ops)


def density_matrix(name) -> np.ndarray:
    return SIM.simulate(build_circuit(name), qubit_order=Q).final_density_matrix   # q0 leftmost


def partial_transpose(rho: np.ndarray) -> np.ndarray:
    """Transpose qubit B only: rho[a b, a' b'] -> rho[a b', a' b]."""
    return rho.reshape(2, 2, 2, 2).transpose(0, 3, 2, 1).reshape(4, 4)


def negativity(name) -> float:
    return common.negativity_from_eigenvalues(np.linalg.eigvalsh(partial_transpose(density_matrix(name))))


def is_ppt(name) -> bool:
    return bool(np.linalg.eigvalsh(partial_transpose(density_matrix(name))).min() > -1e-12)


def witness(name) -> float:
    rho = density_matrix(name)
    vals = [float((P(Q[0]) * P(Q[1])).expectation_from_density_matrix(rho, {Q[0]: 0, Q[1]: 1}).real)
            for P in (cirq.X, cirq.Y, cirq.Z)]
    return common.witness_from_correlators(*vals)


if __name__ == "__main__":
    for name in common.STATES:
        print(f"{name:<14} PPT {str(is_ppt(name)):<5}  N {negativity(name):.4f}   <W> {round(witness(name), 6) + 0.0:+.4f}")

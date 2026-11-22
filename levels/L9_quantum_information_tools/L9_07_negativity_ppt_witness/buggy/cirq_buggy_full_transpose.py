"""L9-07 BUGGY (cirq): full_transpose.

The "partial" transpose swaps the indices of both qubits, which is the full transpose. It has the same
eigenvalues as rho, so it is never negative: every state looks PPT and every negativity is 0.
The witness does not use the transpose and still works.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_07_common", Path(__file__).parent.parent / "common.py")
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
    return rho.reshape(2, 2, 2, 2).transpose(2, 3, 0, 1).reshape(4, 4)   # BUG: transposes both qubits


def negativity(name) -> float:
    return common.negativity_from_eigenvalues(np.linalg.eigvalsh(partial_transpose(density_matrix(name))))


def is_ppt(name) -> bool:
    return bool(np.linalg.eigvalsh(partial_transpose(density_matrix(name))).min() > -1e-12)


def witness(name) -> float:
    rho = density_matrix(name)
    vals = [float((P(Q[0]) * P(Q[1])).expectation_from_density_matrix(rho, {Q[0]: 0, Q[1]: 1}).real)
            for P in (cirq.X, cirq.Y, cirq.Z)]
    return common.witness_from_correlators(*vals)

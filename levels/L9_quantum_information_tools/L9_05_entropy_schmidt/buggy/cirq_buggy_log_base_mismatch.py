"""L9-05 BUGGY (cirq): log_base_mismatch.

The entropy uses the natural log, so it is in nats: every value is ln 2 = 0.693 times the value in bits.
Zero stays zero and the ordering of states is unchanged.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)


def build_circuit(name="generic") -> cirq.Circuit:
    ops = []
    for op in common.STATES[name]:
        if op[0] == "h":
            ops.append(cirq.H(Q[op[1]]))
        elif op[0] == "cx":
            ops.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
        elif op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[op[2]]))
        else:
            ops.append(cirq.rz(op[1]).on(Q[op[2]]))
    return cirq.Circuit(ops)


def state(name) -> np.ndarray:
    return SIM.simulate(build_circuit(name), qubit_order=Q).final_state_vector   # q0 leftmost


def reduced(name, keep: int) -> np.ndarray:
    return cirq.density_matrix_from_state_vector(state(name), indices=[keep])


def entropy(rho: np.ndarray) -> float:
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-15]
    return max(0.0, float(-np.sum(w * np.log(w))))                # BUG: natural log, result in nats not bits


def library_entropy(rho: np.ndarray) -> float:
    return float(cirq.von_neumann_entropy(rho, validate=False))


def entanglement_entropy(name, keep=0) -> float:
    return entropy(reduced(name, keep))

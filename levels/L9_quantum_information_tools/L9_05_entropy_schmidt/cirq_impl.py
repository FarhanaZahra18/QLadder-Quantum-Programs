"""L9-05 Entropy and Schmidt decomposition (Cirq).

Same states and entropy (in bits) as qiskit_impl.py; reduced states with cirq.density_matrix_from_state_vector,
library check with cirq.von_neumann_entropy (base 2).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_05_common", Path(__file__).parent / "common.py")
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
    return max(0.0, float(-np.sum(w * np.log2(w))))


def library_entropy(rho: np.ndarray) -> float:
    return float(cirq.von_neumann_entropy(rho, validate=False))


def entanglement_entropy(name, keep=0) -> float:
    return entropy(reduced(name, keep))


if __name__ == "__main__":
    for name in common.STATES:
        lam, rank = common.schmidt(state(name))
        print(f"{name:<9} lambda {np.round(lam, 4)}  rank {rank}  S(A) {entanglement_entropy(name):.4f} bits")

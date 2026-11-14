"""L2-11 Partial trace: one qubit of an entangled pair (Cirq).

cirq.density_matrix_from_state_vector(sv, indices=[k]) keeps the qubits listed in `indices`.
Bell -> I/2 (mixed). Product |+>|0> -> |+><+| (pure).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_11_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)


def build_circuit(state: str = "bell") -> cirq.Circuit:
    ops = [cirq.H(Q[0])] + ([cirq.CNOT(*Q)] if state == "bell" else [cirq.I(Q[1])])
    return cirq.Circuit(*ops)


def reduced(state: str, keep: int) -> np.ndarray:
    sv = cirq.Simulator().simulate(build_circuit(state), qubit_order=Q).final_state_vector
    return cirq.density_matrix_from_state_vector(sv, indices=[keep])  # indices to KEEP


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for s in ("bell", "product"):
        rho = reduced(s, keep=0)
        print(f"{s:<8} qubit 0 alone:\n{rho.real}\n  purity = {common.purity(rho):.2f}   Bloch = {common.bloch(rho)}")

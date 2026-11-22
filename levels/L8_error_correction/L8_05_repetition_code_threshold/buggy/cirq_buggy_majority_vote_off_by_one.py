"""L8-05 BUGGY (cirq): majority_vote_off_by_one.

The decoder returns 1 when at least d//2 qubits read 1, instead of more than d//2. For |1_L> this is
even more forgiving, so its logical error looks better than the formula; for |0_L> a single flip at d = 3
already decodes as 1.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def decode(bits) -> int:
    return int(sum(bits) > len(bits) // 2 - 1)                   # BUG: off by one, ties of d//2 ones go to 1


def encode(d: int, logical: int) -> cirq.Circuit:
    q = cirq.LineQubit.range(d)
    c = cirq.Circuit()
    if logical:
        c.append(cirq.X(q[0]))
    c.append(cirq.CNOT(q[0], q[k]) for k in range(1, d))
    return c


def noisy_distribution(d: int, p: float, logical: int) -> np.ndarray:
    q = cirq.LineQubit.range(d)
    c = encode(d, logical) + cirq.Circuit(cirq.bit_flip(p).on_each(*q))
    rho = SIM.simulate(c, qubit_order=q).final_density_matrix
    return np.real(np.diag(rho))                                  # q0 is the leftmost bit


def logical_error(d: int, p: float, logical: int = 0) -> float:
    return common.logical_error_from_distribution(noisy_distribution(d, p, logical), d, logical, decode)

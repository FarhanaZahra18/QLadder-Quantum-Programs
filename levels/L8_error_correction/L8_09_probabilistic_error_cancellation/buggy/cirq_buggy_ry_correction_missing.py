"""L8-09 BUGGY (cirq): ry_correction_missing.

The sampled Pauli is inserted only after the CNOT noise; at the RY noise locations it is skipped, although its
sign and gamma are still counted. The one-qubit noise is left in, so the estimate is slightly biased.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)
ZZ = cirq.Z(Q[0]) * cirq.Z(Q[1])
PAULI = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def gate(op):
    return cirq.ry(op[1]).on(Q[op[2]]) if op[0] == "ry" else cirq.CNOT(Q[op[1]], Q[op[2]])


def ideal() -> float:
    psi = cirq.Simulator(dtype=np.complex128).simulate(cirq.Circuit(gate(op) for op in common.OPS),
                                                       qubit_order=Q).final_state_vector
    return float(ZZ.expectation_from_state_vector(psi, {Q[0]: 0, Q[1]: 1}).real)


@lru_cache(maxsize=None)
def noisy(pattern=None, p1=common.P1, p2=common.P2) -> float:
    locs = common.locations(common.OPS, p1, p2)
    pattern = pattern or (0,) * len(locs)
    c, k = cirq.Circuit(), 0
    for i, op in enumerate(common.OPS):
        c.append(gate(op))
        while k < len(locs) and locs[k][0] == i:
            _, q, p = locs[k]
            c.append(cirq.depolarize(p).on(Q[q]))
            if pattern[k] and op[0] == "cx":                     # BUG: RY locations never get their Pauli
                c.append(PAULI[common.PAULIS[pattern[k]]](Q[q]))
            k += 1
    rho = SIM.simulate(c, qubit_order=Q).final_density_matrix
    return float(ZZ.expectation_from_density_matrix(rho, {Q[0]: 0, Q[1]: 1}).real)


def pec(n=common.SAMPLES, seed=common.SEED, p1=common.P1, p2=common.P2):
    locs = common.locations(common.OPS, p1, p2)
    counts = common.sample(n, seed, locs)
    return common.combine({pt: noisy(pt, p1, p2) for pt in counts}, counts, common.gamma_total(locs))

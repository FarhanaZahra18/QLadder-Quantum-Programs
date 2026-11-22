"""L8-09 BUGGY (qiskit): ry_correction_missing.

The sampled Pauli is inserted only after the CNOT noise; at the RY noise locations it is skipped, although its
sign and gamma are still counted. The one-qubit noise is left in, so the estimate is slightly biased.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l8_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
ZZ = SparsePauliOp("ZZ")


def depol(p):
    return Kraus([np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)])


def to_circuit(ops) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in ops:
        if op[0] == "ry":
            qc.ry(op[1], op[2])
        else:
            qc.cx(op[1], op[2])
    return qc


def build_circuit() -> QuantumCircuit:
    return to_circuit(common.OPS)


def ideal() -> float:
    return float(Statevector(to_circuit(common.OPS)).expectation_value(ZZ).real)


@lru_cache(maxsize=None)
def noisy(pattern=None, p1=common.P1, p2=common.P2) -> float:
    """<Z0 Z1> with noise; pattern[k] = index into PAULIS of the Pauli inserted after noise location k."""
    LOCS = common.locations(common.OPS, p1, p2)
    pattern = pattern or (0,) * len(LOCS)
    rho = DensityMatrix.from_label("00")
    k = 0
    for i, op in enumerate(common.OPS):
        rho = rho.evolve(to_circuit([op]))
        while k < len(LOCS) and LOCS[k][0] == i:
            _, q, p = LOCS[k]
            rho = rho.evolve(depol(p), [q])
            if pattern[k] and op[0] == "cx":                     # BUG: RY locations never get their Pauli
                qc = QuantumCircuit(2)
                getattr(qc, common.PAULIS[pattern[k]].lower())(q)
                rho = rho.evolve(qc)
            k += 1
    return float(rho.expectation_value(ZZ).real)


def pec(n=common.SAMPLES, seed=common.SEED, p1=common.P1, p2=common.P2):
    """(estimate, standard error) of the ideal <Z0 Z1>."""
    locs = common.locations(common.OPS, p1, p2)
    counts = common.sample(n, seed, locs)
    return common.combine({pt: noisy(pt, p1, p2) for pt in counts}, counts, common.gamma_total(locs))

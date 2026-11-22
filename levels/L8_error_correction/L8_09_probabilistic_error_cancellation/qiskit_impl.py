"""L8-09 Probabilistic error cancellation (Qiskit).

DensityMatrix simulation with depolarising Kraus noise after each gate (as in L8-07). PEC inserts a sampled
Pauli after every noise location; each distinct pattern is simulated once and weighted by its count.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l8_09_common", Path(__file__).parent / "common.py")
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
            if pattern[k]:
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


if __name__ == "__main__":
    print(build_circuit().draw())
    est, se = pec()
    print(f"ideal        {ideal():+.4f}")
    print(f"noisy        {noisy():+.4f}")
    print(f"PEC          {est:+.4f} ± {se:.4f}   ({common.SAMPLES} samples, {len(common.sample())} distinct circuits)")
    print(f"gamma_total  {common.gamma_total():.4f}  -> about {common.gamma_total() ** 2:.2f}x more samples for the same error bar")

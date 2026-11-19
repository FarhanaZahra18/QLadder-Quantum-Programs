"""L7-09 BUGGY (qiskit): recombination_weight_halved.

The four Pauli terms are averaged (factor 1/4) instead of using the identity's factor 1/2, so every
cut result is half the true value. A circuit whose true value is 0 still gives 0.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l7_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(a=common.A, b=common.B, c=common.C) -> QuantumCircuit:
    qc = QuantumCircuit(4)
    qc.ry(a, 0)
    qc.ry(b, 1)
    qc.cz(0, 1)
    qc.ry(c, 1)
    qc.cx(1, 2)
    qc.cx(2, 3)
    return qc


def full_value(a=common.A, b=common.B, c=common.C) -> float:
    return float(Statevector(build_circuit(a, b, c)).expectation_value(SparsePauliOp("ZIIZ")).real)


def upstream(a=common.A, b=common.B) -> dict:
    qc = QuantumCircuit(2)
    qc.ry(a, 0)
    qc.ry(b, 1)
    qc.cz(0, 1)
    sv = Statevector(qc)
    return {p: float(sv.expectation_value(SparsePauliOp(p + "Z")).real) for p in common.PAULIS}   # label: q1 q0


def downstream(c=common.C) -> dict:
    out = {}
    for s in common.PREPS:
        qc = QuantumCircuit(3)                         # fragment qubits 0, 1, 2 = original q1, q2, q3
        if s == "1":
            qc.x(0)
        elif s in "+i":
            qc.h(0)
            if s == "i":
                qc.s(0)
        qc.ry(c, 0)
        qc.cx(0, 1)
        qc.cx(1, 2)
        out[s] = float(Statevector(qc).expectation_value(SparsePauliOp("ZII")).real)        # Z on fragment q2
    return out


def recombine(up: dict, down: dict) -> float:
    ident = down["0"] + down["1"]
    terms = {"I": ident, "Z": down["0"] - down["1"], "X": 2 * down["+"] - ident, "Y": 2 * down["i"] - ident}
    return 0.25 * sum(up[p] * terms[p] for p in common.PAULIS)          # BUG: 1/4 ("average of 4 terms") instead of 1/2


def cut_value(a=common.A, b=common.B, c=common.C) -> float:
    return recombine(upstream(a, b), downstream(c))


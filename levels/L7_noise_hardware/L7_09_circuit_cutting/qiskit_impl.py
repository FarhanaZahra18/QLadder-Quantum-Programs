"""L7-09 Circuit cutting (Qiskit): one wire cut, exact expectation values from Statevector.

The 4-qubit circuit is never simulated in one piece for the cut result: 4 upstream values on 2 qubits
and 4 downstream values on 3 qubits are recombined with the wire-cut weights.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l7_09_common", Path(__file__).parent / "common.py")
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
    return 0.5 * sum(up[p] * terms[p] for p in common.PAULIS)


def cut_value(a=common.A, b=common.B, c=common.C) -> float:
    return recombine(upstream(a, b), downstream(c))


if __name__ == "__main__":
    print(build_circuit().draw())
    print("upstream <Z0 P1>:", {p: round(v, 4) for p, v in upstream().items()})
    print("downstream <Z3> per preparation:", {s: round(v, 4) for s, v in downstream().items()})
    print("cut result  <Z0 Z3>:", round(cut_value(), 6))
    print("uncut result <Z0 Z3>:", round(full_value(), 6))

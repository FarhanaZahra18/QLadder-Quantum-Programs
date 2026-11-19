"""L7-09 Circuit cutting (Cirq). Same fragments and weights as qiskit_impl.py, written by hand.

Cirq has no built-in circuit cutting, so the fragments are separate circuits on fresh qubits.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(4)
SIM = cirq.Simulator(dtype=np.complex128)
PAULI = {"I": cirq.I, "X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def _expect(circuit, qubits, pauli_string) -> float:
    psi = SIM.simulate(circuit, qubit_order=qubits).final_state_vector
    return float(pauli_string.expectation_from_state_vector(psi, {q: i for i, q in enumerate(qubits)}).real)


def build_circuit(a=common.A, b=common.B, c=common.C) -> cirq.Circuit:
    return cirq.Circuit([cirq.ry(a).on(Q[0]), cirq.ry(b).on(Q[1]), cirq.CZ(Q[0], Q[1]),
                         cirq.ry(c).on(Q[1]), cirq.CNOT(Q[1], Q[2]), cirq.CNOT(Q[2], Q[3])])


def full_value(a=common.A, b=common.B, c=common.C) -> float:
    return _expect(build_circuit(a, b, c), Q, cirq.Z(Q[0]) * cirq.Z(Q[3]))


def upstream(a=common.A, b=common.B) -> dict:
    u = Q[:2]
    circuit = cirq.Circuit([cirq.ry(a).on(u[0]), cirq.ry(b).on(u[1]), cirq.CZ(u[0], u[1])])
    return {p: _expect(circuit, u, cirq.PauliString(cirq.Z(u[0]), PAULI[p](u[1]))) for p in common.PAULIS}


def downstream(c=common.C) -> dict:
    d = Q[1:]
    out = {}
    for s in common.PREPS:
        prep = {"0": [cirq.I(d[0])], "1": [cirq.X(d[0])], "+": [cirq.H(d[0])], "i": [cirq.H(d[0]), cirq.S(d[0])]}[s]
        circuit = cirq.Circuit(prep + [cirq.ry(c).on(d[0]), cirq.CNOT(d[0], d[1]), cirq.CNOT(d[1], d[2])])
        out[s] = _expect(circuit, d, cirq.PauliString(cirq.Z(d[2])))
    return out


def recombine(up: dict, down: dict) -> float:
    ident = down["0"] + down["1"]
    terms = {"I": ident, "Z": down["0"] - down["1"], "X": 2 * down["+"] - ident, "Y": 2 * down["i"] - ident}
    return 0.5 * sum(up[p] * terms[p] for p in common.PAULIS)


def cut_value(a=common.A, b=common.B, c=common.C) -> float:
    return recombine(upstream(a, b), downstream(c))


if __name__ == "__main__":
    print(build_circuit())
    print("upstream <Z0 P1>:", {p: round(v, 4) for p, v in upstream().items()})
    print("downstream <Z3> per preparation:", {s: round(v, 4) for s, v in downstream().items()})
    print("cut result  <Z0 Z3>:", round(cut_value(), 6))
    print("uncut result <Z0 Z3>:", round(full_value(), 6))

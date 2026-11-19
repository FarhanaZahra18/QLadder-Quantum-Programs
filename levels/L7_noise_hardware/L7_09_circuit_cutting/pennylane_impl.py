"""L7-09 Circuit cutting (PennyLane). Same fragments and weights as qiskit_impl.py, written by hand.

PennyLane also has qml.cut_circuit with qml.WireCut, which automates the same expansion (not used here).
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev4 = qml.device("default.qubit", wires=4)
dev2 = qml.device("default.qubit", wires=2)
dev3 = qml.device("default.qubit", wires=3)
PAULI = {"I": qml.Identity, "X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


@qml.qnode(dev4)
def _full(a, b, c):
    qml.RY(a, wires=0)
    qml.RY(b, wires=1)
    qml.CZ(wires=[0, 1])
    qml.RY(c, wires=1)
    qml.CNOT(wires=[1, 2])
    qml.CNOT(wires=[2, 3])
    return qml.expval(qml.PauliZ(0) @ qml.PauliZ(3))


@qml.qnode(dev2)
def _up(a, b, p):
    qml.RY(a, wires=0)
    qml.RY(b, wires=1)
    qml.CZ(wires=[0, 1])
    return qml.expval(qml.PauliZ(0) @ PAULI[p](1))


@qml.qnode(dev3)
def _down(c, s):
    if s == "1":
        qml.PauliX(wires=0)
    elif s in "+i":
        qml.Hadamard(wires=0)
        if s == "i":
            qml.S(wires=0)
    qml.RY(c, wires=0)
    qml.CNOT(wires=[0, 1])
    qml.CNOT(wires=[1, 2])
    return qml.expval(qml.PauliZ(2))


def full_value(a=common.A, b=common.B, c=common.C) -> float:
    return float(_full(a, b, c))


def upstream(a=common.A, b=common.B) -> dict:
    return {p: float(_up(a, b, p)) for p in common.PAULIS}


def downstream(c=common.C) -> dict:
    return {s: float(_down(c, s)) for s in common.PREPS}


def recombine(up: dict, down: dict) -> float:
    ident = down["0"] + down["1"]
    terms = {"I": ident, "Z": down["0"] - down["1"], "X": 2 * down["+"] - ident, "Y": 2 * down["i"] - ident}
    return 0.5 * sum(up[p] * terms[p] for p in common.PAULIS)


def cut_value(a=common.A, b=common.B, c=common.C) -> float:
    return recombine(upstream(a, b), downstream(c))


if __name__ == "__main__":
    print(qml.draw(_full)(common.A, common.B, common.C))
    print("upstream <Z0 P1>:", {p: round(v, 4) for p, v in upstream().items()})
    print("downstream <Z3> per preparation:", {s: round(v, 4) for s, v in downstream().items()})
    print("cut result  <Z0 Z3>:", round(cut_value(), 6))
    print("uncut result <Z0 Z3>:", round(full_value(), 6))

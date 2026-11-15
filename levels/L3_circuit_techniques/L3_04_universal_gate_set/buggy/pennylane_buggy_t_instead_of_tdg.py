"""L3-04 BUGGY (pennylane): t_instead_of_tdg.

In the Toffoli construction one T-dagger is written as T. Only PHASES change, so the
truth table on basis inputs is still perfect. Only a unitary (or superposition) check catches it.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

ALLOWED = {"h", "t", "tdg", "cx"}
NAMES = ["S", "Z", "X", "Y", "CZ", "SWAP", "Toffoli"]
NQ = {"CZ": 2, "SWAP": 2, "Toffoli": 3}


def t(w): qml.T(wires=w)
def tdg(w): qml.adjoint(qml.T)(wires=w)
def h(w): qml.Hadamard(wires=w)
def cx(c, x): qml.CNOT(wires=[c, x])


def _toffoli(a, b, c):
    h(c); cx(b, c); tdg(c); cx(a, c); t(c); cx(b, c); tdg(c); cx(a, c)
    t(b); t(c); h(c)
    cx(a, b); t(a); t(b); cx(a, b)  # BUG: T instead of T-dagger on b


def construct(name: str):
    def fn():
        if name == "S":
            t(0); t(0)
        elif name == "Z":
            for _ in range(4): t(0)
        elif name == "X":
            h(0); [t(0) for _ in range(4)]; h(0)
        elif name == "Y":
            tdg(0); tdg(0); h(0); [t(0) for _ in range(4)]; h(0); t(0); t(0)
        elif name == "CZ":
            h(1); cx(0, 1); h(1)
        elif name == "SWAP":
            cx(0, 1); cx(1, 0); cx(0, 1)
        elif name == "Toffoli":
            _toffoli(0, 1, 2)
    return fn


def builtin(name: str):
    return {"S": qml.S(0), "Z": qml.PauliZ(0), "X": qml.PauliX(0), "Y": qml.PauliY(0),
            "CZ": qml.CZ([0, 1]), "SWAP": qml.SWAP([0, 1]), "Toffoli": qml.Toffoli([0, 1, 2])}[name]


def _pair(name):
    wires = list(range(NQ.get(name, 1)))
    return qml.matrix(construct(name), wire_order=wires)(), qml.matrix(builtin(name), wire_order=wires)


def error(name: str) -> float:
    return common.distance(*_pair(name))


def classical_match(name: str) -> bool:
    """Same truth table on basis inputs (what a classical test would check)."""
    return common.same_classical_action(*_pair(name))


_CANON = {"Hadamard": "h", "T": "t", "Adjoint(T)": "tdg", "CNOT": "cx"}


def gates_used(name: str) -> set[str]:
    ops = qml.tape.make_qscript(construct(name))().operations
    return {_CANON.get(op.name, op.name) for op in ops}


def t_count(name: str) -> int:
    ops = qml.tape.make_qscript(construct(name))().operations
    return sum(op.name in ("T", "Adjoint(T)") for op in ops)

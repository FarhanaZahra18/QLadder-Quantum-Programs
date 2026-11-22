"""L8-06 BUGGY (pennylane): wrong_stabiliser_layout.

The bottom X-type boundary stabiliser is measured on qubits 7, 8 instead of 6, 7. X7X8 overlaps Z3Z4Z6Z7 and Z5Z8 on one
qubit each, so it is not a stabiliser: its value on a code state is 0, and a Z error on q6 is no longer seen.
"""
import importlib.util
from functools import reduce
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=common.N)
STABILISERS = (("Z", (1, 2, 4, 5)), ("Z", (3, 4, 6, 7)), ("Z", (0, 3)), ("Z", (5, 8)),
               ("X", (0, 1, 3, 4)), ("X", (4, 5, 7, 8)), ("X", (1, 2)), ("X", (7, 8)))   # BUG: bottom boundary should be 6, 7
PAULI = {"x": qml.PauliX, "y": qml.PauliY, "z": qml.PauliZ}


def encode(state):
    supports, pivots = (common.X_SUPPORTS, common.X_PIVOTS) if state == "0" else (common.Z_SUPPORTS, common.Z_PIVOTS)
    for p, s in zip(pivots, supports):
        qml.Hadamard(wires=p)
        for q in s:
            if q != p:
                qml.CNOT(wires=[p, q])
    if state == "+":
        for q in range(common.N_DATA):
            qml.Hadamard(wires=q)


def extract_syndrome():
    for i, (kind, support) in enumerate(STABILISERS):
        a = common.N_DATA + i
        if kind == "Z":
            for q in support:
                qml.CNOT(wires=[q, a])
        else:
            qml.Hadamard(wires=a)
            for q in support:
                qml.CNOT(wires=[a, q])
            qml.Hadamard(wires=a)


def _prepare(state, kind, qubit):
    encode(state)
    if kind:
        PAULI[kind](wires=qubit)
    extract_syndrome()


@qml.qnode(dev)
def _ancilla_probs(state, kind, qubit):
    _prepare(state, kind, qubit)
    return [qml.probs(wires=common.N_DATA + i) for i in range(len(STABILISERS))]


@qml.qnode(dev)
def _logical(state, kind, qubit, fx, fz):
    _prepare(state, kind, qubit)
    if fx is not None:
        qml.PauliX(wires=fx)
    if fz is not None:
        qml.PauliZ(wires=fz)
    op, support = (qml.PauliZ, common.LOGICAL_Z) if state == "0" else (qml.PauliX, common.LOGICAL_X)
    return qml.expval(reduce(lambda a, b: a @ b, [op(q) for q in support]))


def stabiliser_values(state="0"):
    return [1 - 2 * float(p[1]) for p in _ancilla_probs(state, None, 0)]


def syndrome(state="0", kind=None, qubit=0):
    return [bool(float(p[1]) > 0.75) for p in _ancilla_probs(state, kind, qubit)]   # bit = 1 when <S> < -0.5


def logical_value(state="0", kind=None, qubit=0) -> float:
    fx, fz = common.decode(syndrome(state, kind, qubit))
    return float(_logical(state, kind, qubit, fx, fz))

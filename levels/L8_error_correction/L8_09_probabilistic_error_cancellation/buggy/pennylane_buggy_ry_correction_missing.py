"""L8-09 BUGGY (pennylane): ry_correction_missing.

The sampled Pauli is inserted only after the CNOT noise; at the RY noise locations it is skipped, although its
sign and gamma are still counted. The one-qubit noise is left in, so the estimate is slightly biased.
"""
import importlib.util
from functools import lru_cache
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=2)
PAULI = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


def gate(op):
    if op[0] == "ry":
        qml.RY(op[1], wires=op[2])
    else:
        qml.CNOT(wires=[op[1], op[2]])


@qml.qnode(dev)
def _circuit(pattern, p1, p2):
    locs = common.locations(common.OPS, p1, p2)
    k = 0
    for i, op in enumerate(common.OPS):
        gate(op)
        while k < len(locs) and locs[k][0] == i:
            _, q, p = locs[k]
            qml.DepolarizingChannel(p, wires=q)
            if pattern[k] and op[0] == "cx":                     # BUG: RY locations never get their Pauli
                PAULI[common.PAULIS[pattern[k]]](wires=q)
            k += 1
    return qml.expval(qml.PauliZ(0) @ qml.PauliZ(1))


@qml.qnode(qml.device("default.qubit", wires=2))
def _ideal():
    for op in common.OPS:
        gate(op)
    return qml.expval(qml.PauliZ(0) @ qml.PauliZ(1))


def ideal() -> float:
    return float(_ideal())


@lru_cache(maxsize=None)
def noisy(pattern=None, p1=common.P1, p2=common.P2) -> float:
    pattern = pattern or (0,) * len(common.locations(common.OPS, p1, p2))
    return float(_circuit(pattern, p1, p2))


def pec(n=common.SAMPLES, seed=common.SEED, p1=common.P1, p2=common.P2):
    locs = common.locations(common.OPS, p1, p2)
    counts = common.sample(n, seed, locs)
    return common.combine({pt: noisy(pt, p1, p2) for pt in counts}, counts, common.gamma_total(locs))

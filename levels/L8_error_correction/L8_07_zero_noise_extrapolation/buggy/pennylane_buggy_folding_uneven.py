"""L8-07 BUGGY (pennylane): folding_uneven.

Only the CNOTs are folded; the one-qubit gates are not. The extrapolation still assumes that ALL noise
was multiplied by lambda. If one-qubit gates were noiseless this would be harmless, so a noise model with
two-qubit noise only cannot see the bug.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=2)


def fold(ops, scale: int) -> list:
    k = (scale - 1) // 2
    out = []
    for op in ops:
        out.append(op)
        out += [common.inverse(op), op] * (k if op[0] == "cx" else 0)        # BUG: only the CNOTs are folded
    return out


def _apply(ops, p1, p2):
    for op in ops:
        if op[0] == "ry":
            qml.RY(op[1], wires=op[2])
            if p1:
                qml.DepolarizingChannel(p1, wires=op[2])
        else:
            qml.CNOT(wires=[op[1], op[2]])
            if p2:
                qml.DepolarizingChannel(p2, wires=op[1])
                qml.DepolarizingChannel(p2, wires=op[2])


@qml.qnode(dev)
def _zz(ops, p1, p2):
    _apply(ops, p1, p2)
    return qml.expval(qml.PauliZ(0) @ qml.PauliZ(1))


def ideal() -> float:
    return float(_zz(common.OPS, 0.0, 0.0))


def noisy(ops, p1=common.P1, p2=common.P2) -> float:
    return float(_zz(ops, p1, p2))


def zne(p1=common.P1, p2=common.P2) -> dict:
    values = [noisy(fold(common.OPS, s), p1, p2) for s in common.SCALES]
    return {"values": dict(zip(common.SCALES, values)), "richardson": common.richardson(common.SCALES, values),
            "linear": common.linear(common.SCALES, values)}


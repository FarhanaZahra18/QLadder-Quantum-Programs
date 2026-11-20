"""L8-07 Zero-noise extrapolation (PennyLane). Same folding, noise and extrapolation as qiskit_impl.py,
on default.mixed with qml.DepolarizingChannel (same convention: p/3 for each of X, Y, Z).
(PennyLane also has qml.noise.fold_global and qml.transforms.mitigate_with_zne; not used here.)"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=2)


def fold(ops, scale: int) -> list:
    k = (scale - 1) // 2
    out = []
    for op in ops:
        out.append(op)
        out += [common.inverse(op), op] * k                                  # every gate folded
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


if __name__ == "__main__":
    r = zne()
    print(f"ideal {ideal():.4f} | raw {r['values'][1]:.4f} | Richardson {r['richardson']:.4f}")

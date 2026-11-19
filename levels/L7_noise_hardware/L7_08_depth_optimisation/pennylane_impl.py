"""L7-08 Circuit depth and optimisation (PennyLane).

qml.transforms.cancel_inverses removes H H, X X and CNOT CNOT; qml.transforms.merge_rotations merges
RZ(0.3) RZ(0.5). qml.specs reports depth, number of wires and number of gates.
"""
import importlib.util
import warnings
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
WIRES = list(range(common.N))
dev = qml.device("default.qubit", wires=common.N)
GATES = {"h": qml.Hadamard, "x": qml.PauliX, "rz": qml.RZ, "ry": qml.RY, "cx": qml.CNOT}


def to_qnode(ops):
    def circuit():
        for op in ops:
            if op[0] in ("rz", "ry"):
                GATES[op[0]](op[1], wires=op[2])
            else:
                GATES[op[0]](wires=list(op[1:]))
        return qml.state()
    return qml.QNode(circuit, dev)


def optimise(node):
    return qml.transforms.merge_rotations(qml.transforms.cancel_inverses(node))


def metrics(node) -> dict:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        res = qml.specs(node)().resources
    return {"depth": res.depth, "width": res.num_allocs, "size": res.num_gates}


def unitary(node):
    return qml.matrix(node, wire_order=WIRES)()


def report(ops=common.PROGRAM) -> dict:
    before = to_qnode(ops)
    after = optimise(before)
    u, v = unitary(before), unitary(after)
    return {"before": metrics(before), "after": metrics(after),
            "equivalent": bool(np.isclose(abs(np.trace(u.conj().T @ v)) / 2 ** common.N, 1.0))}


if __name__ == "__main__":
    print(qml.draw(to_qnode(common.PROGRAM))())
    print(qml.draw(optimise(to_qnode(common.PROGRAM)))())
    r = report()
    print("before:", r["before"])
    print("after: ", r["after"])
    print("same unitary:", r["equivalent"])

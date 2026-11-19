"""L7-08 BUGGY (pennylane): width_counted_as_depth.

The metrics report the number of qubits as the depth. On a GHZ circuit (depth 3 on 3 qubits) the
number is right by coincidence, and "depth does not grow after optimisation" still holds.
"""
import importlib.util
import warnings
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_08_common", Path(__file__).parent.parent / "common.py")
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
    return {"depth": res.num_allocs, "width": res.num_allocs, "size": res.num_gates}   # BUG: width reported as depth


def unitary(node):
    return qml.matrix(node, wire_order=WIRES)()


def report(ops=common.PROGRAM) -> dict:
    before = to_qnode(ops)
    after = optimise(before)
    u, v = unitary(before), unitary(after)
    return {"before": metrics(before), "after": metrics(after),
            "equivalent": bool(np.isclose(abs(np.trace(u.conj().T @ v)) / 2 ** common.N, 1.0))}


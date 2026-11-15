"""L3-10 Arbitrary state preparation by hand (PennyLane).
Controlled rotation on a prefix: qml.ctrl(qml.RY(theta, wires=k), control=[0..k-1], control_values=[...]).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def prepare(v):
    levels = common.tree_angles(v)
    for k, level in enumerate(levels):
        for prefix, theta in level.items():
            if k == 0:
                qml.RY(theta, wires=0)
            else:
                qml.ctrl(qml.RY(theta, wires=k), control=list(range(k)),
                         control_values=[int(b) for b in prefix])


def prepared_state(v):
    n = int(np.log2(len(v)))

    @qml.qnode(qml.device("default.qubit", wires=n))
    def circuit():
        prepare(v)
        return qml.state()
    return np.asarray(circuit())


if __name__ == "__main__":
    print("target              | rotations | fidelity | prepared amplitudes")
    for name, v in common.TARGETS.items():
        s = prepared_state(v)
        print(f"{name:19} | {len(v) - 1:9} | {common.fidelity(s, common.normalise(v)):.6f} | {np.round(s.real, 3)}")

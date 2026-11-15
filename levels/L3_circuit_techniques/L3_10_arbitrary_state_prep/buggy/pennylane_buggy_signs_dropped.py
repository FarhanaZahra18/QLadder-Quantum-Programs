"""L3-10 BUGGY (pennylane): signs_dropped.

The angle tree is built from |v| instead of v, so every amplitude comes out POSITIVE.
Probabilities are still exactly right, and non-negative targets are prepared perfectly.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def prepare(v):
    levels = common.tree_angles(np.abs(v))  # BUG: signs dropped; tree built from |amplitudes|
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

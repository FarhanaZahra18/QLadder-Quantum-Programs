"""L9-05 BUGGY (pennylane): log_base_mismatch.

The entropy uses the natural log, so it is in nats: every value is ln 2 = 0.693 times the value in bits.
Zero stays zero and the ordering of states is unchanged.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)
GATES = {"ry": qml.RY, "rz": qml.RZ}


@qml.qnode(dev)
def _state(name):
    for op in common.STATES[name]:
        if op[0] == "h":
            qml.Hadamard(wires=op[1])
        elif op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        else:
            GATES[op[0]](op[1], wires=op[2])
    return qml.state()


def state(name) -> np.ndarray:
    return np.asarray(_state(name))                               # wire 0 is the leftmost bit


def reduced(name, keep: int) -> np.ndarray:
    return np.asarray(qml.math.reduce_statevector(state(name), indices=[keep]))


def entropy(rho: np.ndarray) -> float:
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-15]
    return max(0.0, float(-np.sum(w * np.log(w))))                # BUG: natural log, result in nats not bits


def library_entropy(rho: np.ndarray) -> float:
    return float(qml.math.vn_entropy(rho, indices=[0], base=2))   # default base is e, not 2


def entanglement_entropy(name, keep=0) -> float:
    return entropy(reduced(name, keep))

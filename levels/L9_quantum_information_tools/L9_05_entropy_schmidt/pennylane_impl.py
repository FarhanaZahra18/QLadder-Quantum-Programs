"""L9-05 Entropy and Schmidt decomposition (PennyLane).

Same states and entropy (in bits) as qiskit_impl.py; reduced states with qml.math.reduce_statevector.
Note: qml.math.vn_entropy uses the natural log unless base=2 is passed.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_05_common", Path(__file__).parent / "common.py")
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
    return max(0.0, float(-np.sum(w * np.log2(w))))


def library_entropy(rho: np.ndarray) -> float:
    return float(qml.math.vn_entropy(rho, indices=[0], base=2))   # default base is e, not 2


def entanglement_entropy(name, keep=0) -> float:
    return entropy(reduced(name, keep))


if __name__ == "__main__":
    for name in common.STATES:
        lam, rank = common.schmidt(state(name))
        print(f"{name:<9} lambda {np.round(lam, 4)}  rank {rank}  S(A) {entanglement_entropy(name):.4f} bits")

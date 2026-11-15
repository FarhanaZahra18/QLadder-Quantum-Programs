"""L3-09 BUGGY (pennylane): last_feature_dropped.

Angle encoding skips the last feature (off-by-one), so that qubit stays |0>.
Data whose last value is 0 hides the bug. Basis and amplitude encoding are correct.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l3_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _state(n, body):
    @qml.qnode(qml.device("default.qubit", wires=n))
    def circuit():
        body()
        return qml.state()
    return np.asarray(circuit())


def basis_state(bits: str):
    n = len(bits)
    return _state(n, lambda: qml.BasisEmbedding([int(b) for b in bits], wires=range(n)))


def angle_state(x, x_max: float = 1.0):
    a = common.angles(x, x_max)
    return _state(len(a), lambda: qml.AngleEmbedding(a[:-1], wires=range(len(a)), rotation="Y"))  # BUG: last feature dropped; PennyLane does not complain


def amplitude_state(x):
    n = int(np.ceil(np.log2(len(x))))
    return _state(n, lambda: qml.AmplitudeEmbedding(np.asarray(x, dtype=float), wires=range(n),
                                                    normalize=True, pad_with=0.0))

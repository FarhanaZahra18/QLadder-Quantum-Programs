"""L6-11 BUGGY (pennylane): data_loaded_once.

x is uploaded only in the first layer. The later layers are then just one fixed rotation, so f(x) has
frequency 1 only and can change sign at most twice on [0, 2 pi]. Training still runs and the loss still
falls. On a frequency-1 task (sign(cos x)) it is as good as the correct model; on sign(sin 3x) it fails.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
UPLOAD_LAYERS = [0]                     # BUG: data loaded once only, in the first layer


@qml.qnode(qml.device("default.qubit", wires=1))
def circuit(w, x):
    """w: [n_weights, batch], x: [batch] (or scalars)."""
    for layer in range(common.LAYERS):
        if layer in UPLOAD_LAYERS:
            qml.RY(x, wires=0)
        qml.RZ(w[3 * layer], wires=0)
        qml.RY(w[3 * layer + 1], wires=0)
        qml.RZ(w[3 * layer + 2], wires=0)
    return qml.expval(qml.PauliZ(0))


def predict_batch(ws, xs) -> np.ndarray:
    ws, xs = np.atleast_2d(ws), np.atleast_1d(xs)
    w_cols = np.repeat(ws, len(xs), axis=0).T                 # [n_weights, len(ws) * len(xs)]
    out = circuit(w_cols, np.tile(xs, len(ws)))
    return np.asarray(out).reshape(len(ws), len(xs))


def predict(w, xs) -> np.ndarray:
    return predict_batch([w], xs)[0]


def run(task: str = "sin3x"):
    return common.run_task(predict_batch, task)


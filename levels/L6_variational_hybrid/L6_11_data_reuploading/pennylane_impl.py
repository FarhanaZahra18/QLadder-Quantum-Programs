"""L6-11 Data re-uploading classifier (PennyLane). Same model, data and training as qiskit_impl.py.
All (weights, x) pairs of one training step go through the QNode at once by broadcasting arrays.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
UPLOAD_LAYERS = range(common.LAYERS)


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


if __name__ == "__main__":
    print(qml.draw(circuit)(common.W0, 0.7))
    for task in ("sin3x", "cosx"):
        w, hist, acc_tr, acc_te = run(task)
        print(f"task sign({task}): loss {hist[0]:.3f} -> {hist[-1]:.3f} | train accuracy {acc_tr:.2f} | test accuracy {acc_te:.2f}")

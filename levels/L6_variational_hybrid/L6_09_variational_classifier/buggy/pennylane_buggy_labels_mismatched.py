"""L6-09 BUGGY (pennylane): labels_mismatched.

The training labels are shifted by one position, so each input is paired with its neighbour's label.
Training still runs: the loss falls and the accuracy on these (wrong) training pairs beats chance.
Only the held-out test set, which has the correct pairs, shows that the model learned the wrong thing.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


@qml.qnode(qml.device("default.qubit", wires=2))
def circuit(w, x0, x1):
    qml.RY(x0, wires=0)
    qml.RY(x1, wires=1)
    qml.RY(w[0], wires=0)
    qml.RY(w[1], wires=1)
    qml.CNOT(wires=[0, 1])
    qml.RY(w[2], wires=0)
    qml.RY(w[3], wires=1)
    return qml.expval(qml.PauliZ(0))


def predict(w, xs) -> np.ndarray:
    xs = np.atleast_2d(xs)
    return np.atleast_1d(np.asarray(circuit(np.asarray(w), xs[:, 0], xs[:, 1])))


def training_set():
    return common.TRAIN_X, np.roll(common.TRAIN_Y, 1)        # BUG: labels shifted by one, so each x gets its neighbour's label


def run():
    x, y = training_set()
    w, b, hist = common.train(predict, x, y)
    return w, b, hist, common.accuracy(predict, w, b, x, y), common.accuracy(predict, w, b, common.TEST_X, common.TEST_Y)


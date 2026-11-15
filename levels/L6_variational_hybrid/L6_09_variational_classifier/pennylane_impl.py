"""L6-09 Variational classifier (PennyLane). Same model, data and training as qiskit_impl.py.
All points go through the QNode at once: passing an array of angles to qml.RY broadcasts over the batch.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_09_common", Path(__file__).parent / "common.py")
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
    return common.TRAIN_X, common.TRAIN_Y


def run():
    x, y = training_set()
    w, b, hist = common.train(predict, x, y)
    return w, b, hist, common.accuracy(predict, w, b, x, y), common.accuracy(predict, w, b, common.TEST_X, common.TEST_Y)


if __name__ == "__main__":
    print(qml.draw(circuit)(common.W0, common.TRAIN_X[0, 0], common.TRAIN_X[0, 1]))
    w, b, hist, acc_tr, acc_te = run()
    print("loss (MSE) at steps 0 / 10 / 30 / 60:", " / ".join(f"{hist[i]:.4f}" for i in (0, 10, 30, 60)))
    print("trained weights", np.round(w, 3), "bias", round(b, 3))
    print(f"train accuracy {acc_tr:.2f} | test accuracy {acc_te:.2f}")

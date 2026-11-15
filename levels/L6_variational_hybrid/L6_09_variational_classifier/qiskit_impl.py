"""L6-09 Variational classifier (Qiskit).

Encode a 2-D point with RY(x0), RY(x1), apply a trainable 2-qubit circuit, and read f(x) = <Z0> + b.
Train the 4 circuit weights and the bias b on 20 labelled points (mean squared error, parameter-shift
gradients), then measure accuracy on 20 unseen test points.
All points are run in one Estimator call by binding an array of parameter values (broadcasting).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp

_spec = importlib.util.spec_from_file_location("l6_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
X = ParameterVector("x", 2)
W = ParameterVector("w", 4)
Z0 = SparsePauliOp("IZ")                   # little-endian: Z on qubit 0
ESTIMATOR = StatevectorEstimator()


def model() -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(X[0], 0)
    qc.ry(X[1], 1)
    qc.ry(W[0], 0)
    qc.ry(W[1], 1)
    qc.cx(0, 1)
    qc.ry(W[2], 0)
    qc.ry(W[3], 1)
    return qc


QC = model()
ORDER = list(QC.parameters)                 # Qiskit sorts parameters by name: w[0..3], x[0..1]


def build_circuit():
    return QC.assign_parameters({**dict(zip(X, common.TRAIN_X[0])), **dict(zip(W, common.W0))})


def predict(w, xs) -> np.ndarray:
    """<Z0> for every row of xs, in one Estimator call."""
    xs = np.atleast_2d(xs)
    lookup = {**{X[i]: xs[:, i] for i in range(2)}, **{W[i]: np.full(len(xs), w[i]) for i in range(4)}}
    values = np.column_stack([lookup[p] for p in ORDER])
    return np.asarray(ESTIMATOR.run([(QC, Z0, values)]).result()[0].data.evs)


def training_set():
    return common.TRAIN_X, common.TRAIN_Y


def run():
    x, y = training_set()
    w, b, hist = common.train(predict, x, y)
    return w, b, hist, common.accuracy(predict, w, b, x, y), common.accuracy(predict, w, b, common.TEST_X, common.TEST_Y)


if __name__ == "__main__":
    print(QC.draw())
    print(f"data: {len(common.TRAIN_Y)} train ({int((common.TRAIN_Y > 0).sum())} of class +1), "
          f"{len(common.TEST_Y)} test ({int((common.TEST_Y > 0).sum())} of class +1)")
    w, b, hist, acc_tr, acc_te = run()
    print("loss (MSE) at steps 0 / 10 / 30 / 60:", " / ".join(f"{hist[i]:.4f}" for i in (0, 10, 30, 60)))
    print("trained weights", np.round(w, 3), "bias", round(b, 3))
    print(f"train accuracy {acc_tr:.2f} | test accuracy {acc_te:.2f}")

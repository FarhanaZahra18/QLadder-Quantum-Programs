"""L6-09 BUGGY (qiskit): labels_mismatched.

The training labels are shifted by one position, so each input is paired with its neighbour's label.
Training still runs: the loss falls and the accuracy on these (wrong) training pairs beats chance.
Only the held-out test set, which has the correct pairs, shows that the model learned the wrong thing.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import ParameterVector
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp

_spec = importlib.util.spec_from_file_location("l6_09_common", Path(__file__).parent.parent / "common.py")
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
    return common.TRAIN_X, np.roll(common.TRAIN_Y, 1)        # BUG: labels shifted by one, so each x gets its neighbour's label


def run():
    x, y = training_set()
    w, b, hist = common.train(predict, x, y)
    return w, b, hist, common.accuracy(predict, w, b, x, y), common.accuracy(predict, w, b, common.TEST_X, common.TEST_Y)


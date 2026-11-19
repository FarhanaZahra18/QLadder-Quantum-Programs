"""L6-11 BUGGY (qiskit): data_loaded_once.

x is uploaded only in the first layer. The later layers are then just one fixed rotation, so f(x) has
frequency 1 only and can change sign at most twice on [0, 2 pi]. Training still runs and the loss still
falls. On a frequency-1 task (sign(cos x)) it is as good as the correct model; on sign(sin 3x) it fails.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter, ParameterVector
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp

_spec = importlib.util.spec_from_file_location("l6_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
UPLOAD_LAYERS = [0]                     # BUG: data loaded once only, in the first layer
X = Parameter("x")
W = ParameterVector("w", 3 * common.LAYERS)
ESTIMATOR = StatevectorEstimator()


def model() -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for layer in range(common.LAYERS):
        if layer in UPLOAD_LAYERS:
            qc.ry(X, 0)
        qc.rz(W[3 * layer], 0)
        qc.ry(W[3 * layer + 1], 0)
        qc.rz(W[3 * layer + 2], 0)
    return qc


QC = model()
ORDER = list(QC.parameters)


def build_circuit():
    return QC.assign_parameters({X: 0.7, **dict(zip(W, common.W0))})


def predict_batch(ws, xs) -> np.ndarray:
    """<Z> for every (weights, x) pair: one Estimator call, result shape [len(ws), len(xs)]."""
    ws, xs = np.atleast_2d(ws), np.atleast_1d(xs)
    lookup = {X: np.tile(xs, len(ws)), **{W[i]: np.repeat(ws[:, i], len(xs)) for i in range(len(W))}}
    values = np.column_stack([lookup[p] for p in ORDER])
    evs = ESTIMATOR.run([(QC, SparsePauliOp("Z"), values)]).result()[0].data.evs
    return np.asarray(evs).reshape(len(ws), len(xs))


def predict(w, xs) -> np.ndarray:
    return predict_batch([w], xs)[0]


def run(task: str = "sin3x"):
    return common.run_task(predict_batch, task)


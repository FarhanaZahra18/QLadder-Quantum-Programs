"""L6-11 Data re-uploading classifier (Qiskit).

A single qubit can learn a complicated 1-D decision rule if the input x is loaded again in every layer:
    3 x [ RY(x), then trainable RZ(a) RY(b) RZ(c) ],   f(x) = <Z>
Task: label sign(sin 3x) on [0, 2 pi], which has 6 sign regions. Trained by parameter-shift gradient
descent; every point runs in one Estimator call per weight setting.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit import Parameter, ParameterVector
from qiskit.primitives import StatevectorEstimator
from qiskit.quantum_info import SparsePauliOp

_spec = importlib.util.spec_from_file_location("l6_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
UPLOAD_LAYERS = range(common.LAYERS)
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


if __name__ == "__main__":
    print(QC.draw())
    results = {task: run(task) for task in ("sin3x", "cosx")}
    for task, (w, hist, acc_tr, acc_te) in results.items():
        print(f"task sign({task}): loss {hist[0]:.3f} -> {hist[-1]:.3f} | train accuracy {acc_tr:.2f} | test accuracy {acc_te:.2f}")
    w = results["sin3x"][0]
    grid = (np.arange(24) + 0.5) * 2 * np.pi / 24
    print("learned sign(f) on 24 grid points:", "".join("+" if v > 0 else "-" for v in predict(w, grid)))
    print("target  sign(sin 3x)             :", "".join("+" if v > 0 else "-" for v in np.sin(3 * grid)))

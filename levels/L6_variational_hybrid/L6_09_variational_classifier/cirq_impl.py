"""L6-09 Variational classifier (Cirq). Same model, data and training as qiskit_impl.py.
The circuit uses sympy symbols; all points are run with one simulate_expectation_values_sweep call.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np
import sympy

_spec = importlib.util.spec_from_file_location("l6_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
XS = sympy.symbols("x0 x1")
WS = sympy.symbols("w0:4")
SIM = cirq.Simulator(dtype=np.complex128)
CIRCUIT = cirq.Circuit([cirq.ry(XS[0]).on(Q[0]), cirq.ry(XS[1]).on(Q[1]),
                        cirq.ry(WS[0]).on(Q[0]), cirq.ry(WS[1]).on(Q[1]), cirq.CNOT(Q[0], Q[1]),
                        cirq.ry(WS[2]).on(Q[0]), cirq.ry(WS[3]).on(Q[1])])
Z0 = cirq.Z(Q[0])


def predict(w, xs) -> np.ndarray:
    xs = np.atleast_2d(xs)
    sweep = [cirq.ParamResolver({XS[0]: p[0], XS[1]: p[1], **{WS[i]: w[i] for i in range(4)}}) for p in xs]
    res = SIM.simulate_expectation_values_sweep(CIRCUIT, observables=[Z0], params=sweep, qubit_order=Q)
    return np.array([float(np.real(r[0])) for r in res])


def training_set():
    return common.TRAIN_X, common.TRAIN_Y


def run():
    x, y = training_set()
    w, b, hist = common.train(predict, x, y)
    return w, b, hist, common.accuracy(predict, w, b, x, y), common.accuracy(predict, w, b, common.TEST_X, common.TEST_Y)


if __name__ == "__main__":
    print(CIRCUIT)
    w, b, hist, acc_tr, acc_te = run()
    print("loss (MSE) at steps 0 / 10 / 30 / 60:", " / ".join(f"{hist[i]:.4f}" for i in (0, 10, 30, 60)))
    print("trained weights", np.round(w, 3), "bias", round(b, 3))
    print(f"train accuracy {acc_tr:.2f} | test accuracy {acc_te:.2f}")

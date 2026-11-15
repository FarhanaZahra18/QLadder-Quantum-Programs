"""L6-09 BUGGY (cirq): labels_mismatched.

The training labels are shifted by one position, so each input is paired with its neighbour's label.
Training still runs: the loss falls and the accuracy on these (wrong) training pairs beats chance.
Only the held-out test set, which has the correct pairs, shows that the model learned the wrong thing.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np
import sympy

_spec = importlib.util.spec_from_file_location("l6_09_common", Path(__file__).parent.parent / "common.py")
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
    return common.TRAIN_X, np.roll(common.TRAIN_Y, 1)        # BUG: labels shifted by one, so each x gets its neighbour's label


def run():
    x, y = training_set()
    w, b, hist = common.train(predict, x, y)
    return w, b, hist, common.accuracy(predict, w, b, x, y), common.accuracy(predict, w, b, common.TEST_X, common.TEST_Y)


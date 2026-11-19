"""L6-11 BUGGY (cirq): data_loaded_once.

x is uploaded only in the first layer. The later layers are then just one fixed rotation, so f(x) has
frequency 1 only and can change sign at most twice on [0, 2 pi]. Training still runs and the loss still
falls. On a frequency-1 task (sign(cos x)) it is as good as the correct model; on sign(sin 3x) it fails.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np
import sympy

_spec = importlib.util.spec_from_file_location("l6_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
UPLOAD_LAYERS = [0]                     # BUG: data loaded once only, in the first layer
Q = cirq.LineQubit(0)
XS = sympy.Symbol("x")
WS = sympy.symbols(f"w0:{3 * common.LAYERS}")
SIM = cirq.Simulator(dtype=np.complex128)


def model() -> cirq.Circuit:
    ops = []
    for layer in range(common.LAYERS):
        if layer in UPLOAD_LAYERS:
            ops.append(cirq.ry(XS).on(Q))
        ops += [cirq.rz(WS[3 * layer]).on(Q), cirq.ry(WS[3 * layer + 1]).on(Q), cirq.rz(WS[3 * layer + 2]).on(Q)]
    return cirq.Circuit(ops)


CIRCUIT = model()


def simulate(w, x) -> float:
    """<Z> from cirq.Simulator on the symbolic circuit (slow; used as a check)."""
    res = SIM.simulate_expectation_values(CIRCUIT, observables=[cirq.Z(Q)],
                                          param_resolver=cirq.ParamResolver({XS: x, **dict(zip(WS, w))}))
    return float(np.real(res[0]))


def predict_batch(ws, xs) -> np.ndarray:
    ws, xs = np.atleast_2d(ws), np.atleast_1d(xs)
    enc = np.array([cirq.unitary(cirq.ry(x)) for x in xs])                       # [n_x, 2, 2]
    out = np.zeros((len(ws), len(xs)))
    for k, w in enumerate(ws):
        states = np.tile(np.array([1, 0], dtype=complex), (len(xs), 1))          # [n_x, 2]
        for layer in range(common.LAYERS):
            if layer in UPLOAD_LAYERS:
                states = np.einsum("nij,nj->ni", enc, states)
            a, b, c = w[3 * layer: 3 * layer + 3]
            layer_u = cirq.unitary(cirq.Circuit([cirq.rz(a).on(Q), cirq.ry(b).on(Q), cirq.rz(c).on(Q)]))
            states = states @ layer_u.T
        out[k] = np.abs(states[:, 0]) ** 2 - np.abs(states[:, 1]) ** 2
    return out


def predict(w, xs) -> np.ndarray:
    return predict_batch([w], xs)[0]


def run(task: str = "sin3x"):
    return common.run_task(predict_batch, task)


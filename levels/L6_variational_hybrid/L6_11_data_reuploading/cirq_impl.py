"""L6-11 Data re-uploading classifier (Cirq). Same model, data and training as qiskit_impl.py.
The circuit is built with sympy symbols (see CIRCUIT). For training speed, predict_batch does not run the
simulator 380 times per step: it takes each gate's matrix from cirq.unitary and applies them in numpy.
test_L6_11 checks that this gives the same <Z> as cirq.Simulator on the symbolic circuit.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np
import sympy

_spec = importlib.util.spec_from_file_location("l6_11_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
UPLOAD_LAYERS = range(common.LAYERS)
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


if __name__ == "__main__":
    print(CIRCUIT)
    for task in ("sin3x", "cosx"):
        w, hist, acc_tr, acc_te = run(task)
        print(f"task sign({task}): loss {hist[0]:.3f} -> {hist[-1]:.3f} | train accuracy {acc_tr:.2f} | test accuracy {acc_te:.2f}")

"""L6-14 Quantum autoencoder (PennyLane). Same encoder, training and decoding as qiskit_impl.py.
Decoder: qml.adjoint(encoder)(t, wires=DECODE_WIRES), with q2 a fresh |0>.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_14_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DECODE_WIRES = (0, 2)
dev = qml.device("default.qubit", wires=3)


def prepare(a):
    qml.RY(2 * a, wires=0)
    qml.CNOT(wires=[0, 1])


def encoder(t, wires=(0, 1)):
    w0, w1 = wires
    qml.RY(t[0], wires=w0)
    qml.RY(t[1], wires=w1)
    qml.CNOT(wires=[w0, w1])
    qml.RY(t[2], wires=w0)
    qml.RY(t[3], wires=w1)


@qml.qnode(dev)
def _trash(t, a):
    prepare(a)
    encoder(t)
    return qml.probs(wires=1)


@qml.qnode(dev)
def autoencoder(t, a):
    prepare(a)
    encoder(t)
    qml.adjoint(encoder)(t, wires=DECODE_WIRES)
    return qml.state()


def trash_p0(t, a) -> float:
    return float(_trash(np.asarray(t), a)[0])


def reconstruction_fidelity(t, a) -> float:
    return common.reduced_fidelity(np.asarray(autoencoder(np.asarray(t), a)), common.psi(a), keep=DECODE_WIRES)


def run():
    return common.train(trash_p0)


if __name__ == "__main__":
    print(qml.draw(autoencoder)(common.T0, common.TRAIN_A[0]))
    t, hist = run()
    print("training cost at steps 0 / 10 / 30 / 60:", " / ".join(f"{hist[i]:.5f}" for i in (0, 10, 30, 60)))
    for a in list(common.TRAIN_A) + list(common.TEST_A):
        print(f"a = {a:.2f}: reconstruction fidelity {reconstruction_fidelity(t, a):.5f} | untrained "
              f"{reconstruction_fidelity(common.T0, a):.5f}")

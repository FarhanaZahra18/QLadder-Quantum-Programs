"""L9-13 BUGGY (pennylane): phase_misses_qubit_0.

The phase loop starts at qubit 1, so only N - 1 qubits sense the field. GHZ still beats the product probe and
all states stay valid, but the Fisher information is (N - 1)^2 instead of N^2, and for N = 1 nothing is sensed.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DEVS = {n: qml.device("default.qubit", wires=n) for n in common.N_VALUES}


def encode(n, phi):
    for q in range(1, n):                                         # BUG: q0 gets no phase
        qml.RZ(phi, wires=q)


def _probe(kind, n, phi):
    if kind == "ghz":
        qml.Hadamard(wires=0)
        for q in range(n - 1):
            qml.CNOT(wires=[q, q + 1])
    else:
        for q in range(n):
            qml.Hadamard(wires=q)
    encode(n, phi)


def _qnodes(n):
    @qml.qnode(DEVS[n])
    def st(kind, phi):
        _probe(kind, n, phi)
        return qml.state()

    @qml.qnode(DEVS[n])
    def pr(kind, phi):
        _probe(kind, n, phi)
        if kind == "ghz":
            for q in reversed(range(n - 1)):
                qml.CNOT(wires=[q, q + 1])
            qml.Hadamard(wires=0)
            return qml.probs(wires=0)
        for q in range(n):
            qml.Hadamard(wires=q)
        return qml.probs(wires=range(n))
    return st, pr


QNODES = {n: _qnodes(n) for n in common.N_VALUES}


def state(kind, n, phi) -> np.ndarray:
    return np.asarray(QNODES[n][0](kind, phi))


def readout_probs(kind, n, phi) -> np.ndarray:
    return np.asarray(QNODES[n][1](kind, phi))


def fisher(kind, n, phi=common.PHI):
    return (common.qfi(lambda p: state(kind, n, p), phi), common.cfi(lambda p: readout_probs(kind, n, p), phi))

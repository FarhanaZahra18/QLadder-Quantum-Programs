"""L9-13 GHZ sensing: standard vs Heisenberg limit (PennyLane).

Same probes and readouts as qiskit_impl.py on default.qubit; states from qml.state, readouts from qml.probs.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l9_13_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DEVS = {n: qml.device("default.qubit", wires=n) for n in common.N_VALUES}


def encode(n, phi):
    for q in range(n):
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


if __name__ == "__main__":
    for n in common.N_VALUES:
        fp, cp = fisher("product", n)
        fg, cg = fisher("ghz", n)
        print(f"N = {n}: product F_Q {fp:.4f} (readout {cp:.4f})   GHZ F_Q {fg:.4f} (readout {cg:.4f})")

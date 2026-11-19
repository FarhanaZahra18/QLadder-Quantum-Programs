"""L7-04 BUGGY (pennylane): coherent_error_labelled_random.

The systematic over-rotation RX(eps) is modelled as a random bit flip with the same one-gate error
p = sin^2(eps/2). After one gate the two are indistinguishable, but over many gates the "coherent" error now
grows linearly, lowers the purity, and is classified as incoherent.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=1)


def coherent_error():
    qml.BitFlip(np.sin(common.EPS / 2) ** 2, wires=0)      # BUG: over-rotation modelled as a random flip


def incoherent_error():
    qml.BitFlip(common.P, wires=0)


@qml.qnode(dev)
def _run(kind, n):
    for _ in range(n):
        qml.PauliX(wires=0)
        coherent_error() if kind == "coherent" else incoherent_error()
    return qml.density_matrix(wires=0)


def run(kind: str, n: int) -> np.ndarray:
    return np.asarray(_run(kind, n))


def table():
    return {kind: {n: common.infidelity(run(kind, n), n) for n in common.NS} for kind in ("coherent", "incoherent")}


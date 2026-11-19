"""L7-04 Coherent vs incoherent errors (PennyLane). Same experiment as qiskit_impl.py on default.mixed:
coherent error qml.RX(eps), incoherent error qml.BitFlip(p).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=1)


def coherent_error():
    qml.RX(common.EPS, wires=0)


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


if __name__ == "__main__":
    print(qml.draw(_run)("coherent", 2))
    t = table()
    for kind in t:
        print(f"{kind}: 1-F {[round(t[kind][n], 4) for n in common.NS]} | exponent {common.growth_exponent(t[kind]):.2f}"
              f" -> {common.classify(t[kind])}")

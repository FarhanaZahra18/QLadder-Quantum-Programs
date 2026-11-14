"""L2-11 Partial trace: one qubit of an entangled pair (PennyLane).

qml.density_matrix(wires=[k]) returns the reduced density matrix of the wires you KEEP.
Bell -> I/2 (mixed). Product |+>|0> -> |+><+| (pure).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_11_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def reduced(state: str, keep: int) -> np.ndarray:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        if state == "bell":
            qml.CNOT(wires=[0, 1])
        return qml.density_matrix(wires=[keep])  # wires to KEEP

    return np.asarray(circuit())


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for s in ("bell", "product"):
        rho = reduced(s, keep=0)
        print(f"{s:<8} qubit 0 alone:\n{rho.real}\n  purity = {common.purity(rho):.2f}   Bloch = {common.bloch(rho)}")

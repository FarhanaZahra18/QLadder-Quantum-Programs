"""L1-11 Global vs relative phase (PennyLane).

Careful: qml.GlobalPhase(phi) multiplies the state by e^(-i*phi) (minus sign!),
so to get e^(+i*pi/4) we pass -pi/4.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l1_11_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

STATES = ("plus", "plus_global", "plus_relative")


def state(kind: str) -> np.ndarray:
    dev = qml.device("default.qubit", wires=1)

    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        if kind == "plus_global":
            qml.GlobalPhase(-np.pi / 4)        # e^(-i*(-pi/4)) = e^(i*pi/4)
        elif kind == "plus_relative":
            qml.PhaseShift(np.pi / 2, wires=0)  # only the |1> part gets i
        return qml.state()

    return np.asarray(circuit())


def same_physical_state(a: np.ndarray, b: np.ndarray) -> bool:
    return common.same_physical_state(a, b)


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    ref = state("plus")
    for k in STATES:
        sv = state(k)
        print(f"{k:<14} sv={sv}  bloch={common.bloch(sv)}  X-basis probs={common.probs_x_basis(sv)}"
              f"  equal arrays? {np.allclose(sv, ref)!s:<5}  same physical state? {same_physical_state(sv, ref)}")

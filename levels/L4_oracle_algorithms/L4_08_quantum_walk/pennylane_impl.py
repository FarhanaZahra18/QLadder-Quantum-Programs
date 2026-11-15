"""L4-08 Discrete-time quantum walk on a cycle of 16 sites (PennyLane).
Wire 0 = coin, wires 1-4 = position (wire 1 most significant). Same walk as qiskit_impl.py.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l4_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
NP = common.N_POS
POS = list(range(1, NP + 1))
dev = qml.device("default.qubit", wires=NP + 1)


def _mcx(controls, target):
    qml.MultiControlledX(wires=controls + [target])


def shift():
    for j in range(NP):
        _mcx([0] + POS[j + 1:], POS[j])          # +1 when coin = 1
    qml.PauliX(wires=0)
    for j in reversed(range(NP)):
        _mcx([0] + POS[j + 1:], POS[j])          # -1 when coin = 0
    qml.PauliX(wires=0)


@qml.qnode(dev)
def _probs(steps):
    qml.PauliX(wires=POS[0])
    qml.Hadamard(wires=0)
    qml.S(wires=0)
    for _ in range(steps):
        qml.Hadamard(wires=0)                    # coin toss every step
        shift()
    return qml.probs(wires=POS)


def position_probs(steps: int) -> np.ndarray:
    return np.asarray(_probs(steps))


if __name__ == "__main__":
    print("t | spread quantum | spread classical | P(back at start) quantum vs classical")
    for t in range(8):
        p, c = position_probs(t), common.classical_probs(t)
        print(f"{t} |     {common.spread(p):.3f}      |      {common.spread(c):.3f}       | {p[common.START]:.3f} vs {c[common.START]:.3f}")

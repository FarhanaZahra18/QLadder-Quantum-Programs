"""L4-02 BUGGY (pennylane): missing_final_h_layer.

The second H layer is forgotten, so the inputs are measured in the wrong basis:
P(000) = 1/8 for EVERY f and the classifier always answers "balanced".
Tests that only use balanced functions pass.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l4_02_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
ANS = N
dev = qml.device("default.qubit", wires=N + 1)


def oracle(name: str):
    if name == "const1":
        qml.PauliX(wires=ANS)
    elif name.startswith("parity_"):
        for i, s in enumerate(name.split("_")[1]):
            if s == "1":
                qml.CNOT(wires=[i, ANS])
    elif name == "x0_xor_x1x2":
        qml.CNOT(wires=[0, ANS])
        qml.Toffoli(wires=[1, 2, ANS])


@qml.qnode(dev)
def _dj(name):
    qml.PauliX(wires=ANS)
    for w in range(N + 1):
        qml.Hadamard(wires=w)
    oracle(name)
    pass                                 # BUG: final H layer on the inputs missing
    return qml.probs(wires=list(range(N)))


@qml.qnode(dev)
def _truth(name, bits):
    qml.BasisState(np.array(bits + [0]), wires=range(N + 1))
    oracle(name)
    return qml.probs(wires=ANS)


def input_distribution(name: str) -> dict[str, float]:
    return {format(k, f"0{N}b"): round(float(p), 6) for k, p in enumerate(_dj(name)) if p > 1e-9}


def p_zero(name: str) -> float:
    return input_distribution(name).get("0" * N, 0.0)


def classify(name: str) -> str:
    return "constant" if p_zero(name) > 0.5 else "balanced"


def oracle_truth(name: str) -> dict[str, int]:
    out = {}
    for k in range(2 ** N):
        x = format(k, f"0{N}b")
        out[x] = int(round(float(_truth(name, [int(c) for c in x])[1])))
    return out

"""BUGGY VARIANT of L2-16 (PennyLane).

Bug: sifting keeps EVERY round, including those where Alice and Bob used different bases.
In mismatched rounds Bob's bit is a coin flip, so the error rate is ~25% even with NO eavesdropper:
a false alarm that would make Alice and Bob throw away every key.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_16_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def measure_batch(bit, a_basis, e_basis, b_basis, shots, seed):
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        if bit:
            qml.PauliX(wires=0)
        if a_basis:
            qml.Hadamard(wires=0)       # Alice: X basis
        if e_basis is not None:         # Eve intercepts
            if e_basis:
                qml.Hadamard(wires=0)
            qml.measure(0)
            if e_basis:
                qml.Hadamard(wires=0)
        if b_basis:
            qml.Hadamard(wires=0)       # Bob: X basis
        return qml.sample(wires=0)

    return np.asarray(circuit()).astype(int).reshape(-1)


def run(n: int = 2000, eve: bool = False, seed: int = 7) -> dict:
    keep_all = lambda a_bases, b_bases: np.ones(len(a_bases), dtype=bool)  # BUG: should keep a_bases == b_bases
    return common.run_bb84(measure_batch, n, eve, seed, sift=keep_all)


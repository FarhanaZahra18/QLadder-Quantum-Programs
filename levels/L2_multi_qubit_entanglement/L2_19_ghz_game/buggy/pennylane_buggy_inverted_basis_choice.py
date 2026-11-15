"""BUGGY VARIANT of L2-19 (PennyLane).

Bug: the input-to-basis mapping is inverted: players measure Y on input 0 and X on input 1.
The GHZ state gives no fixed parity for YYY or XXY-type products, so every question becomes a coin flip.
Win rate drops from 100% to ~50%, worse than the classical 75%.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_19_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def play(question: str, shots: int = 500, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=3, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        qml.CNOT(wires=[0, 1])
        qml.CNOT(wires=[1, 2])                  # shared GHZ state
        for q, bit in enumerate(question):
            if bit == "0":                      # BUG: inverted, Y must be used when the input is 1
                qml.adjoint(qml.S)(wires=q)
            qml.Hadamard(wires=q)
        return qml.counts(wires=[0, 1, 2])

    return {str(k): int(v) for k, v in circuit().items()}


def quantum_win_rate(shots: int = 500, seed: int = 42) -> float:
    return common.win_rate(play, shots=shots, seed=seed)


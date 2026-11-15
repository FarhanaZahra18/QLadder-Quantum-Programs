"""BUGGY VARIANT of L2-19 (Cirq).

Bug: the input-to-basis mapping is inverted: players measure Y on input 0 and X on input 1.
The GHZ state gives no fixed parity for YYY or XXY-type products, so every question becomes a coin flip.
Win rate drops from 100% to ~50%, worse than the classical 75%.
"""
import importlib.util
from pathlib import Path

import cirq

_spec = importlib.util.spec_from_file_location("l2_19_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(3)


def build_circuit(question: str = "011") -> cirq.Circuit:
    c = cirq.Circuit(cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1]), cirq.CNOT(Q[1], Q[2]))   # shared GHZ state
    for q, bit in zip(Q, question):
        c.append(([cirq.S(q) ** -1] if bit == "0" else []) + [cirq.H(q)])  # BUG: inverted, should be bit == "1"
    c.append(cirq.measure(*Q, key="m"))
    return c


def play(question: str, shots: int = 500, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(question), repetitions=shots).histogram(key="m")
    return {format(k, "03b"): v for k, v in hist.items()}


def quantum_win_rate(shots: int = 500, seed: int = 42) -> float:
    return common.win_rate(play, shots=shots, seed=seed)


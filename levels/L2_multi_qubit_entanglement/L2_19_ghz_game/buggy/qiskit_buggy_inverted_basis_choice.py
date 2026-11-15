"""BUGGY VARIANT of L2-19 (Qiskit).

Bug: the input-to-basis mapping is inverted: players measure Y on input 0 and X on input 1.
The GHZ state gives no fixed parity for YYY or XXY-type products, so every question becomes a coin flip.
Win rate drops from 100% to ~50%, worse than the classical 75%.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

_spec = importlib.util.spec_from_file_location("l2_19_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(question: str = "011") -> QuantumCircuit:
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(1, 2)             # shared GHZ state
    qc.barrier()
    for q, bit in enumerate(question):
        if bit == "0":      # BUG: inverted, Y must be used when the input is 1
            qc.sdg(q)
        qc.h(q)             # X measurement = H
    qc.measure_all()
    return qc


def play(question: str, shots: int = 500, seed: int | None = 42) -> dict[str, int]:
    counts = StatevectorSampler(seed=seed).run([build_circuit(question)], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}  # player order a b c


def quantum_win_rate(shots: int = 500, seed: int = 42) -> float:
    return common.win_rate(play, shots=shots, seed=seed)


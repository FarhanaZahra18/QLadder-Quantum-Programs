"""L2-19 GHZ game, Mermin's version (PennyLane).

Shared GHZ state; input 0 -> measure X (H), input 1 -> measure Y (S-dagger, H). Wins 100% vs 75% classical.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_19_common", Path(__file__).with_name("common.py"))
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
            if bit == "1":
                qml.adjoint(qml.S)(wires=q)     # Y measurement
            qml.Hadamard(wires=q)
        return qml.counts(wires=[0, 1, 2])

    return {str(k): int(v) for k, v in circuit().items()}


def quantum_win_rate(shots: int = 500, seed: int = 42) -> float:
    return common.win_rate(play, shots=shots, seed=seed)


if __name__ == "__main__":
    print(f"Best classical win rate: {common.best_classical_win_rate():.0%}")
    for q in common.INPUTS:
        print(f"  question {q} -> answers {play(q)}  all win? {all(common.wins(q, a) for a in play(q))}")
    print(f"Quantum win rate: {quantum_win_rate():.0%}")

"""L2-19 GHZ game, Mermin's version (Cirq).

Shared GHZ state; input 0 -> measure X (H), input 1 -> measure Y (S-dagger, H). Wins 100% vs 75% classical.
"""
import importlib.util
from pathlib import Path

import cirq

_spec = importlib.util.spec_from_file_location("l2_19_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(3)


def build_circuit(question: str = "011") -> cirq.Circuit:
    c = cirq.Circuit(cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1]), cirq.CNOT(Q[1], Q[2]))   # shared GHZ state
    for q, bit in zip(Q, question):
        c.append(([cirq.S(q) ** -1] if bit == "1" else []) + [cirq.H(q)])
    c.append(cirq.measure(*Q, key="m"))
    return c


def play(question: str, shots: int = 500, seed: int | None = 42) -> dict[str, int]:
    hist = cirq.Simulator(seed=seed).run(build_circuit(question), repetitions=shots).histogram(key="m")
    return {format(k, "03b"): v for k, v in hist.items()}


def quantum_win_rate(shots: int = 500, seed: int = 42) -> float:
    return common.win_rate(play, shots=shots, seed=seed)


if __name__ == "__main__":
    print(build_circuit("011"))
    print(f"Best classical win rate: {common.best_classical_win_rate():.0%}")
    for q in common.INPUTS:
        print(f"  question {q} -> answers {play(q)}  all win? {all(common.wins(q, a) for a in play(q))}")
    print(f"Quantum win rate: {quantum_win_rate():.0%}")

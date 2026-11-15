"""L2-19 GHZ game, Mermin's version (Qiskit).

Three players each get a bit (r, s, t) with r XOR s XOR t = 0, and answer a bit (a, b, c), without talking.
They WIN if a XOR b XOR c == r OR s OR t.
  * Best classical strategy: 75% (one of the 4 questions is always lost).
  * Quantum: share (|000> + |111>)/sqrt(2); input 0 -> measure X, input 1 -> measure Y.  Wins 100%.
Measure X: H.  Measure Y: S-dagger, then H (L1-12). Outcome 0 means +1, 1 means -1.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler

_spec = importlib.util.spec_from_file_location("l2_19_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(question: str = "011") -> QuantumCircuit:
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.cx(0, 1)
    qc.cx(1, 2)             # shared GHZ state
    qc.barrier()
    for q, bit in enumerate(question):
        if bit == "1":
            qc.sdg(q)       # Y measurement = S-dagger then H
        qc.h(q)             # X measurement = H
    qc.measure_all()
    return qc


def play(question: str, shots: int = 500, seed: int | None = 42) -> dict[str, int]:
    counts = StatevectorSampler(seed=seed).run([build_circuit(question)], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}  # player order a b c


def quantum_win_rate(shots: int = 500, seed: int = 42) -> float:
    return common.win_rate(play, shots=shots, seed=seed)


if __name__ == "__main__":
    print(build_circuit("011").draw())
    print(f"Best classical win rate: {common.best_classical_win_rate():.0%}")
    for q in common.INPUTS:
        print(f"  question {q} -> answers {play(q)}  all win? {all(common.wins(q, a) for a in play(q))}")
    print(f"Quantum win rate: {quantum_win_rate():.0%}")

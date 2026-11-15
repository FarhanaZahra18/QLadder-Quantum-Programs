"""L4-05 Grover search, 2 qubits (Qiskit).

Find the one marked item w among N = 4. Classically: up to 3 guesses. Grover: 1 iteration, 100%.
  start:     H H                    (uniform superposition)
  oracle:    flip the sign of |w>   (X where w has a 0, CZ, undo the X; open controls as in L3-02)
  diffusion: reflect about the mean: H H, X X, CZ, X X, H H
For N = 4, one iteration gives exactly |w>. More iterations OVERSHOOT (see L4-06).
w is written qubit-0-first.
"""
import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector


def oracle(qc: QuantumCircuit, w: str):
    zeros = [i for i, b in enumerate(w) if b == "0"]
    if zeros:
        qc.x(zeros)
    qc.cz(0, 1)
    if zeros:
        qc.x(zeros)


def diffusion(qc: QuantumCircuit):
    qc.h([0, 1])
    qc.x([0, 1])
    qc.cz(0, 1)
    qc.x([0, 1])
    qc.h([0, 1])


def build_circuit(w: str = "10", iterations: int = 1) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h([0, 1])
    for _ in range(iterations):
        qc.barrier()
        oracle(qc, w)
        qc.barrier()
        diffusion(qc)
    return qc


def probabilities(w: str, iterations: int = 1) -> np.ndarray:
    """P of |00>, |01>, |10>, |11> (qubit-0-first)."""
    return Statevector.from_instruction(build_circuit(w, iterations)).reverse_qargs().probabilities()


def p_success(w: str, iterations: int = 1) -> float:
    return float(probabilities(w, iterations)[int(w, 2)])


def most_likely(w: str, iterations: int = 1) -> str:
    return format(int(np.argmax(probabilities(w, iterations))), "02b")   # ties -> first index


def counts(w: str, shots: int = 1000, seed: int = 42) -> dict[str, int]:
    qc = build_circuit(w)
    qc.measure_all()
    raw = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in raw.items()}


if __name__ == "__main__":
    print(build_circuit("10").draw())
    print("marked | P(success) after 0, 1, 2, 3 iterations | 1000 shots, 1 iteration")
    for w in ("00", "01", "10", "11"):
        ps = [round(p_success(w, k), 3) for k in range(4)]
        print(f"  {w}   | {ps}                  | {counts(w)}")

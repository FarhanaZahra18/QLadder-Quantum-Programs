"""L3-05 Swap test (Qiskit).

q0 = ancilla, q1 = state a, q2 = state b.
    H(q0) -> controlled-SWAP(q0; q1, q2) -> H(q0) -> measure q0
P(ancilla = 0) = (1 + |<a|b>|^2) / 2, so |<a|b>|^2 = 2 P(0) - 1.
Identical states: P(0) = 1. Orthogonal states: P(0) = 1/2.
The states are never measured directly: the test compares them without learning them.
"""
import importlib.util
from pathlib import Path

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l3_05_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(a=(1.0, 0.5), b=(2.1, -0.4), measure: bool = False) -> QuantumCircuit:
    qc = QuantumCircuit(QuantumRegister(3, "q"), ClassicalRegister(1, "c"))
    for q, (theta, phi) in ((1, a), (2, b)):
        qc.ry(theta, q)
        qc.p(phi, q)
    qc.barrier()
    qc.h(0)
    qc.cswap(0, 1, 2)
    qc.h(0)
    if measure:
        qc.measure(0, 0)
    return qc


def p0(a, b) -> float:
    qc = build_circuit(a, b).remove_final_measurements(inplace=False)
    return float(Statevector.from_instruction(qc).probabilities([0])[0])


def estimate_overlap(a, b, shots: int = 4000, seed: int = 42) -> float:
    res = StatevectorSampler(seed=seed).run([build_circuit(a, b, measure=True)], shots=shots).result()
    counts = res[0].data.c.get_counts()
    return 2 * counts.get("0", 0) / shots - 1


if __name__ == "__main__":
    print(build_circuit().draw())
    print("pair            | |<a|b>|^2 | P(0) exact | estimate (4000 shots)")
    for name, (a, b) in common.PAIRS.items():
        print(f"{name:15} | {common.overlap_sq(a, b):9.3f} | {p0(a, b):10.3f} | {estimate_overlap(a, b):.3f}")

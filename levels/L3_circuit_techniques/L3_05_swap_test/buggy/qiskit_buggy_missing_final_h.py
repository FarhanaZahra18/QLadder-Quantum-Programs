"""L3-05 BUGGY (qiskit): missing_final_h.

The final H on the ancilla is forgotten, so P(0) = 1/2 for EVERY pair and the
overlap estimate is always ~0. Orthogonal pairs (true answer 0) hide the bug.
"""
import importlib.util
from pathlib import Path

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l3_05_common", Path(__file__).parent.parent / "common.py")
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
    pass  # BUG: final H on the ancilla missing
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

"""L3-12 BUGGY (qiskit): condition_reads_wrong_bit.

The feed-forward condition reads a bit that is always 0, so the correction NEVER runs:
no reset, no copy. If q0 starts in |0> (theta = 0) nothing needed correcting, so it looks fine.
"""
import math

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer.primitives import SamplerV2


def build_circuit(theta: float = 2.0) -> QuantumCircuit:
    qc = QuantumCircuit(QuantumRegister(2, "q"), ClassicalRegister(3, "c"))
    qc.ry(theta, 0)
    qc.measure(0, 0)                               # mid-circuit measurement -> c0
    with qc.if_test((qc.clbits[1], 1)):            # BUG: reads c1 (not written yet, always 0) instead of c0
        qc.x(0)                                    # reset q0
        qc.x(1)                                    # copy m into q1
    qc.measure(0, 1)
    qc.measure(1, 2)
    return qc


def run(theta: float, shots: int = 2000, seed: int = 42) -> dict[str, int]:
    counts = SamplerV2(seed=seed).run([build_circuit(theta)], shots=shots).result()[0].data.c.get_counts()
    return {k[::-1]: v for k, v in counts.items()}          # 'c2c1c0' -> 'm f0 f1' order

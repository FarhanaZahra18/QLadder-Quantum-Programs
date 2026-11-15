"""L3-12 Mid-circuit measurement + feed-forward (Qiskit).

    q0 = RY(theta)|0>  ->  measure q0 into m  ->  if m == 1: X(q0) and X(q1)  ->  measure both
  * ACTIVE RESET: q0 always ends in |0>, whatever m was.
  * COPY: q1 always ends equal to m (a classical bit copied back into a qubit).
P(m = 1) = sin^2(theta / 2). Every outcome is reported as "m f0 f1" (mid, final q0, final q1).
Classical bits: c0 = m, c1 = final q0, c2 = final q1.
StatevectorSampler can't run if_test, so Aer's SamplerV2 is used (as in L2-13).
"""
import math

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer.primitives import SamplerV2


def build_circuit(theta: float = 2.0) -> QuantumCircuit:
    qc = QuantumCircuit(QuantumRegister(2, "q"), ClassicalRegister(3, "c"))
    qc.ry(theta, 0)
    qc.measure(0, 0)                               # mid-circuit measurement -> c0
    with qc.if_test((qc.clbits[0], 1)):            # feed-forward on c0
        qc.x(0)                                    # reset q0
        qc.x(1)                                    # copy m into q1
    qc.measure(0, 1)
    qc.measure(1, 2)
    return qc


def run(theta: float, shots: int = 2000, seed: int = 42) -> dict[str, int]:
    counts = SamplerV2(seed=seed).run([build_circuit(theta)], shots=shots).result()[0].data.c.get_counts()
    return {k[::-1]: v for k, v in counts.items()}          # 'c2c1c0' -> 'm f0 f1' order


if __name__ == "__main__":
    print(build_circuit().draw())
    print("theta | counts 'm f0 f1'              | P(m=1)  expected")
    for theta in (0.0, 1.0, 2.0, 3.14159):
        c = run(theta)
        p1 = sum(v for k, v in c.items() if k[0] == "1") / sum(c.values())
        print(f"{theta:.2f}  | {str(dict(sorted(c.items()))):29} | {p1:.3f}   {math.sin(theta / 2) ** 2:.3f}")

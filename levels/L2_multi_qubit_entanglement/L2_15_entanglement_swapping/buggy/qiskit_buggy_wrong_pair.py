"""BUGGY VARIANT of L2-15 (Qiskit).

Bug: the middle station does its Bell measurement on the WRONG pair (q0, q2 instead of q1, q2).
Now q1 and q3 end up entangled, not q0 and q3, so the (q0, q3) check is random.
"""
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer.primitives import SamplerV2


def build_circuit(corrections: bool = True) -> QuantumCircuit:
    q = QuantumRegister(4, "q")
    mid = ClassicalRegister(2, "mid")
    chk = ClassicalRegister(2, "chk")
    qc = QuantumCircuit(q, mid, chk)
    for a, b in [(0, 1), (2, 3)]:   # two independent Bell pairs
        qc.h(a)
        qc.cx(a, b)
    qc.barrier()
    qc.cx(0, 2)                      # BUG: measures q0, q2; the station holds q1 and q2
    qc.h(0)
    qc.measure(0, mid[0])            # ma
    qc.measure(2, mid[1])            # mb
    qc.barrier()
    if corrections:
        with qc.if_test((mid[1], 1)):
            qc.x(3)                  # X if mb
        with qc.if_test((mid[0], 1)):
            qc.z(3)                  # Z if ma
    qc.barrier()
    qc.cx(0, 3)                      # check: undo a Bell pair on (q0, q3)
    qc.h(0)
    qc.measure(0, chk[0])
    qc.measure(3, chk[1])
    return qc


def run(shots: int = 1000, seed: int | None = 42, corrections: bool = True):
    """Returns (check counts for q0 q3, middle station's ma mb counts). Check must be '00' every time."""
    data = SamplerV2(seed=seed).run([build_circuit(corrections)], shots=shots).result()[0].data
    flip = lambda c: {k[::-1]: v for k, v in c.items()}  # Qiskit is little-endian -> qubit-order first
    return flip(data.chk.get_counts()), flip(data.mid.get_counts())


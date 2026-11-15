"""L2-15 Entanglement swapping (Qiskit).

Start with two separate Bell pairs: (q0, q1) and (q2, q3).
A middle station does a Bell measurement on q1 and q2 -> bits ma, mb.
Fix q3:  X if mb,  Z if ma   (exactly the teleportation corrections from L2-13)
Now q0 and q3 form a Bell pair |Phi+>, although no gate ever acted on both of them.

CHECK: undo a Bell pair on (q0, q3) (CNOT then H, L2-10) and measure: must give 00 every time.
Uses Qiskit Aer's SamplerV2 because of the if_test blocks.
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
    qc.cx(1, 2)                      # middle station: Bell measurement on q1, q2
    qc.h(1)
    qc.measure(1, mid[0])            # ma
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


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    chk, mid = run()
    print("With corrections:    check (q0 q3) =", chk, "  middle station bits =", mid)
    print("Without corrections: check (q0 q3) =", run(corrections=False)[0], " <- a random Bell state each time")

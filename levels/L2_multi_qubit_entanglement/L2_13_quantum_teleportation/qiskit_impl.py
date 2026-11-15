"""L2-13 Quantum teleportation (Qiskit).

Alice has an unknown state |psi> on qubit 0. She and Bob share a Bell pair (qubits 1 and 2).
  1. Alice does a Bell measurement on qubits 0 and 1 (L2-10)  -> 2 classical bits (m0, m1)
  2. She sends the 2 bits to Bob (ordinary communication)
  3. Bob fixes qubit 2:  if m1: apply X,  if m0: apply Z    -> qubit 2 is now |psi>
The state moves without the qubit itself travelling. Alice's copy is destroyed (no cloning, L2-12).

To CHECK it worked, Bob applies the inverse of the preparation and measures: he must get 0 every time.
Note: Qiskit's StatevectorSampler can't run if-statements; we use Qiskit Aer's SamplerV2.
"""
import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer.primitives import SamplerV2


def build_circuit(theta: float = 1.0, phi: float = 0.5, check: bool = True) -> QuantumCircuit:
    q = QuantumRegister(3, "q")
    alice = ClassicalRegister(2, "alice")
    bob = ClassicalRegister(1, "bob")
    qc = QuantumCircuit(q, alice, bob)
    qc.ry(theta, 0)          # the "unknown" state |psi>
    qc.p(phi, 0)
    qc.barrier()
    qc.h(1)                  # shared Bell pair between Alice (q1) and Bob (q2)
    qc.cx(1, 2)
    qc.barrier()
    qc.cx(0, 1)              # Alice: Bell measurement on q0, q1
    qc.h(0)
    qc.measure(0, alice[0])  # m0
    qc.measure(1, alice[1])  # m1
    qc.barrier()
    with qc.if_test((alice[1], 1)):
        qc.x(2)              # Bob: X if m1 = 1
    with qc.if_test((alice[0], 1)):
        qc.z(2)              # Bob: Z if m0 = 1
    if check:
        qc.p(-phi, 2)        # undo the preparation: |psi> -> |0>
        qc.ry(-theta, 2)
    qc.measure(2, bob[0])
    return qc


def run(theta: float = 1.0, phi: float = 0.5, shots: int = 1000, seed: int | None = 42):
    """Returns (Bob's check counts, Alice's m0m1 counts). Bob must read '0' every time."""
    data = SamplerV2(seed=seed).run([build_circuit(theta, phi)], shots=shots).result()[0].data
    alice = {k[::-1]: v for k, v in data.alice.get_counts().items()}  # m0 first
    return dict(data.bob.get_counts()), alice


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    for theta, phi in [(0, 0), (np.pi, 0), (np.pi / 2, 0), (1.0, 0.5), (2.2, -1.3)]:
        bob, alice = run(theta, phi)
        print(f"teleport RY({theta:.2f}) P({phi:.2f}):  Bob's check {bob}   Alice's bits m0m1 {alice}")

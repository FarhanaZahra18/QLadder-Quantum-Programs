"""BUGGY VARIANT of L2-13 (Qiskit).

Bug: Bob's corrections are wired to the wrong bits: X is controlled by m0 and Z by m1.
Teleportation still works whenever m0 = m1 (half the shots), so it fails only some of the time.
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
    with qc.if_test((alice[0], 1)):  # BUG: X must be controlled by m1
        qc.x(2)
    with qc.if_test((alice[1], 1)):  # BUG: Z must be controlled by m0
        qc.z(2)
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


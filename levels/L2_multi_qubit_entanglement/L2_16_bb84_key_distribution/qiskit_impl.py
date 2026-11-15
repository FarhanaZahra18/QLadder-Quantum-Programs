"""L2-16 BB84 quantum key distribution (Qiskit).

Each round: Alice encodes a random bit in a random basis (Z: |0>,|1>  or  X: |+>,|->).
Optionally Eve measures in a random basis and re-sends what she saw. Bob measures in a random basis.
They publicly compare BASES (not bits) and keep matching rounds: the "sifted key" (~50% of rounds).
  No Eve:   keys match exactly (error rate QBER = 0)
  With Eve: ~25% errors -> Alice and Bob detect her and throw the key away.
Eve's mid-circuit measurement needs Qiskit Aer's SamplerV2.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer.primitives import SamplerV2

_spec = importlib.util.spec_from_file_location("l2_16_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(bit: int = 1, a_basis: int = 1, e_basis: int | None = 0, b_basis: int = 1) -> QuantumCircuit:
    q = QuantumRegister(1, "q")
    eve_c, bob_c = ClassicalRegister(1, "eve"), ClassicalRegister(1, "bob")
    qc = QuantumCircuit(q, eve_c, bob_c)
    if bit:
        qc.x(0)
    if a_basis:
        qc.h(0)                 # Alice: X basis
    if e_basis is not None:     # Eve intercepts: measure in her basis, re-send what she saw
        if e_basis:
            qc.h(0)
        qc.measure(0, eve_c[0])
        if e_basis:
            qc.h(0)
    if b_basis:
        qc.h(0)                 # Bob: X basis
    qc.measure(0, bob_c[0])
    return qc


def measure_batch(bit, a_basis, e_basis, b_basis, shots, seed):
    data = SamplerV2(seed=seed).run([build_circuit(bit, a_basis, e_basis, b_basis)], shots=shots).result()[0].data
    return np.array([int(b) for b in data.bob.get_bitstrings()])


def run(n: int = 2000, eve: bool = False, seed: int = 7) -> dict:
    return common.run_bb84(measure_batch, n, eve, seed)


if __name__ == "__main__":
    print(build_circuit().draw())
    for eve in (False, True):
        r = run(eve=eve)
        print(f"Eve {'ON ' if eve else 'OFF'}: sifted {len(r['alice_key'])} of 2000 bits ({r['sift_fraction']:.0%}),"
              f" QBER = {r['qber']:.1%},  first 16 bits A={''.join(map(str, r['alice_key'][:16]))}"
              f" B={''.join(map(str, r['bob_key'][:16]))}")

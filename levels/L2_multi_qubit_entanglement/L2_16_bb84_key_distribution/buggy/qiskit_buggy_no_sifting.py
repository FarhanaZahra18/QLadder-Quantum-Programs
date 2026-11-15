"""BUGGY VARIANT of L2-16 (Qiskit).

Bug: sifting keeps EVERY round, including those where Alice and Bob used different bases.
In mismatched rounds Bob's bit is a coin flip, so the error rate is ~25% even with NO eavesdropper:
a false alarm that would make Alice and Bob throw away every key.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer.primitives import SamplerV2

_spec = importlib.util.spec_from_file_location("l2_16_common", Path(__file__).parent.parent / "common.py")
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
    keep_all = lambda a_bases, b_bases: np.ones(len(a_bases), dtype=bool)  # BUG: should keep a_bases == b_bases
    return common.run_bb84(measure_batch, n, eve, seed, sift=keep_all)


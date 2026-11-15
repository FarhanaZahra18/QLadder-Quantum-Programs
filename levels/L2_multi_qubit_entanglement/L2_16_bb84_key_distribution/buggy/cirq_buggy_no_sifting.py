"""BUGGY VARIANT of L2-16 (Cirq).

Bug: sifting keeps EVERY round, including those where Alice and Bob used different bases.
In mismatched rounds Bob's bit is a coin flip, so the error rate is ~25% even with NO eavesdropper:
a false alarm that would make Alice and Bob throw away every key.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_16_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit(0)


def build_circuit(bit: int = 1, a_basis: int = 1, e_basis: int | None = 0, b_basis: int = 1) -> cirq.Circuit:
    c = cirq.Circuit()
    if bit:
        c.append(cirq.X(Q))
    if a_basis:
        c.append(cirq.H(Q))                 # Alice: X basis
    if e_basis is not None:                 # Eve intercepts
        c.append([cirq.H(Q)] if e_basis else [])
        c.append(cirq.measure(Q, key="eve"))
        c.append([cirq.H(Q)] if e_basis else [])
    if b_basis:
        c.append(cirq.H(Q))                 # Bob: X basis
    c.append(cirq.measure(Q, key="bob"))
    return c


def measure_batch(bit, a_basis, e_basis, b_basis, shots, seed):
    res = cirq.Simulator(seed=seed).run(build_circuit(bit, a_basis, e_basis, b_basis), repetitions=shots)
    return res.measurements["bob"][:, 0].astype(int)


def run(n: int = 2000, eve: bool = False, seed: int = 7) -> dict:
    keep_all = lambda a_bases, b_bases: np.ones(len(a_bases), dtype=bool)  # BUG: should keep a_bases == b_bases
    return common.run_bb84(measure_batch, n, eve, seed, sift=keep_all)


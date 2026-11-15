"""L2-16 BB84 quantum key distribution (Cirq).

Eve's intercept = a mid-circuit cirq.measure() in her basis. Protocol logic lives in common.py.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_16_common", Path(__file__).with_name("common.py"))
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
    return common.run_bb84(measure_batch, n, eve, seed)


if __name__ == "__main__":
    print(build_circuit())
    for eve in (False, True):
        r = run(eve=eve)
        print(f"Eve {'ON ' if eve else 'OFF'}: sifted {len(r['alice_key'])} of 2000 bits ({r['sift_fraction']:.0%}),"
              f" QBER = {r['qber']:.1%},  first 16 bits A={''.join(map(str, r['alice_key'][:16]))}"
              f" B={''.join(map(str, r['bob_key'][:16]))}")

"""L2-17 E91 (Ekert) quantum key distribution (Cirq).

Shared |Phi+>; Alice and Bob measure along random angles in the X-Z plane (ry(-angle), then Z).
Eve (optional) measures Bob's qubit mid-circuit. Protocol logic in common.py.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_17_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)


def build_circuit(alice_angle: float = 0.0, bob_angle: float = np.pi / 4, eve: bool = False) -> cirq.Circuit:
    a, b = Q
    c = cirq.Circuit(cirq.H(a), cirq.CNOT(a, b))           # shared Bell pair
    if eve:
        c.append(cirq.measure(b, key="eve"))               # Eve measures Bob's qubit in Z
    c.append([cirq.ry(-alice_angle)(a), cirq.ry(-bob_angle)(b), cirq.measure(a, b, key="res")])
    return c


def measure_batch(alice_angle, bob_angle, eve, shots, seed):
    m = cirq.Simulator(seed=seed).run(build_circuit(alice_angle, bob_angle, eve), repetitions=shots).measurements["res"]
    return m[:, 0].astype(int), m[:, 1].astype(int)


def run(n: int = 4000, eve: bool = False, seed: int = 11) -> dict:
    return common.run_e91(measure_batch, n, eve, seed)


if __name__ == "__main__":
    print(build_circuit())
    for eve in (False, True):
        r = run(eve=eve)
        print(f"Eve {'ON ' if eve else 'OFF'}: S = {r['S']:.2f} (classical limit 2, quantum max 2.83)"
              f"   key {len(r['alice_key'])} bits, QBER = {r['qber']:.1%}")

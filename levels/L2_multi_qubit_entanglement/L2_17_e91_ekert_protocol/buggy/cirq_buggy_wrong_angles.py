"""BUGGY VARIANT of L2-17 (Cirq).

Bug: Bob is given ALICE's angle list (0, pi/4, pi/2) instead of his own (pi/4, pi/2, 3pi/4).
Key rounds now pair different angles (~15% errors) and the CHSH value drops to exactly 2 (no violation):
with no eavesdropper at all, the protocol wrongly concludes the line is insecure.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_17_common", Path(__file__).parent.parent / "common.py")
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
    return common.run_e91(measure_batch, n, eve, seed, bob_angles=common.ALICE)  # BUG: should be common.BOB


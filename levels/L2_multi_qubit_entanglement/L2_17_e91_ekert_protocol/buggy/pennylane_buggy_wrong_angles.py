"""BUGGY VARIANT of L2-17 (PennyLane).

Bug: Bob is given ALICE's angle list (0, pi/4, pi/2) instead of his own (pi/4, pi/2, 3pi/4).
Key rounds now pair different angles (~15% errors) and the CHSH value drops to exactly 2 (no violation):
with no eavesdropper at all, the protocol wrongly concludes the line is insecure.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_17_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def measure_batch(alice_angle, bob_angle, eve, shots, seed):
    dev = qml.device("default.qubit", wires=2, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        qml.Hadamard(wires=0)
        qml.CNOT(wires=[0, 1])          # shared Bell pair
        if eve:
            qml.measure(1)              # Eve measures Bob's qubit in Z
        qml.RY(-alice_angle, wires=0)
        qml.RY(-bob_angle, wires=1)
        return qml.sample(wires=[0, 1])

    s = np.asarray(circuit()).astype(int).reshape(shots, 2)
    return s[:, 0], s[:, 1]


def run(n: int = 4000, eve: bool = False, seed: int = 11) -> dict:
    return common.run_e91(measure_batch, n, eve, seed, bob_angles=common.ALICE)  # BUG: should be common.BOB


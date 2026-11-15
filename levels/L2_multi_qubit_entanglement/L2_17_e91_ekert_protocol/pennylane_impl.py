"""L2-17 E91 (Ekert) quantum key distribution (PennyLane).

Shared |Phi+>; Alice and Bob measure along random angles in the X-Z plane (RY(-angle), then Z).
Eve (optional) measures Bob's qubit mid-circuit with qml.measure(1). Protocol logic in common.py.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_17_common", Path(__file__).with_name("common.py"))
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
    return common.run_e91(measure_batch, n, eve, seed)


if __name__ == "__main__":
    for eve in (False, True):
        r = run(eve=eve)
        print(f"Eve {'ON ' if eve else 'OFF'}: S = {r['S']:.2f} (classical limit 2, quantum max 2.83)"
              f"   key {len(r['alice_key'])} bits, QBER = {r['qber']:.1%}")

"""L2-16 BB84 quantum key distribution (PennyLane).

Eve's intercept = a mid-circuit qml.measure() in her basis. Protocol logic lives in common.py.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_16_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def measure_batch(bit, a_basis, e_basis, b_basis, shots, seed):
    dev = qml.device("default.qubit", wires=1, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        if bit:
            qml.PauliX(wires=0)
        if a_basis:
            qml.Hadamard(wires=0)       # Alice: X basis
        if e_basis is not None:         # Eve intercepts
            if e_basis:
                qml.Hadamard(wires=0)
            qml.measure(0)
            if e_basis:
                qml.Hadamard(wires=0)
        if b_basis:
            qml.Hadamard(wires=0)       # Bob: X basis
        return qml.sample(wires=0)

    return np.asarray(circuit()).astype(int).reshape(-1)


def run(n: int = 2000, eve: bool = False, seed: int = 7) -> dict:
    return common.run_bb84(measure_batch, n, eve, seed)


if __name__ == "__main__":
    for eve in (False, True):
        r = run(eve=eve)
        print(f"Eve {'ON ' if eve else 'OFF'}: sifted {len(r['alice_key'])} of 2000 bits ({r['sift_fraction']:.0%}),"
              f" QBER = {r['qber']:.1%},  first 16 bits A={''.join(map(str, r['alice_key'][:16]))}"
              f" B={''.join(map(str, r['bob_key'][:16]))}")

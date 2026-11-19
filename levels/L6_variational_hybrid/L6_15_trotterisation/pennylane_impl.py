"""L6-15 Time evolution with Trotterisation (PennyLane). Same Trotter circuit as qiskit_impl.py:
qml.IsingZZ(-2 J dt) on each bond, qml.RX(-2 h dt) on each qubit, n times.
(PennyLane also has qml.TrotterProduct; not used, so the gates match the other frameworks one to one.)
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_15_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N


@qml.qnode(qml.device("default.qubit", wires=N))
def trotter_circuit(n, t=common.T, j=common.J, h=common.H_FIELD):
    dt = t / n
    for _ in range(n):
        for q in range(N - 1):
            qml.IsingZZ(-2 * j * dt, wires=[q, q + 1])
        for q in range(N):
            qml.RX(-2 * h * dt, wires=q)
    return qml.state()


def state(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> np.ndarray:
    return np.asarray(trotter_circuit(n, t, j, h))


if __name__ == "__main__":
    print(qml.draw(trotter_circuit)(2))
    exact = common.exact_state()
    print("steps n | infidelity 1 - F | <Z0>")
    for n in common.STEPS:
        s = state(n)
        print(f"{n:7} | {1 - common.fidelity(s, exact):.2e}          | {common.z0(s):+.5f}")

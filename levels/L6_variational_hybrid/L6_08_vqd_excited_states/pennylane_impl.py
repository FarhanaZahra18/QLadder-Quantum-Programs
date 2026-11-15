"""L6-08 Excited states with VQD (PennyLane). Same ansatz, penalty and optimiser as qiskit_impl.py.
Energy and overlaps both come from one qml.state() call; H is turned into a matrix with qml.matrix.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
_OPS = {"X": qml.PauliX, "Z": qml.PauliZ}


def _op(label):
    ops = [_OPS[ch](wires=k) for k, ch in enumerate(label) if ch != "I"]
    return qml.prod(*ops) if len(ops) > 1 else ops[0]


H = qml.Hamiltonian([c for c, _ in common.TERMS], [_op(p) for _, p in common.TERMS])
HMAT = qml.matrix(H, wire_order=[0, 1])


@qml.qnode(qml.device("default.qubit", wires=2))
def _state(t):
    qml.RY(t[0], wires=0)
    qml.RY(t[1], wires=1)
    for layer in range(common.LAYERS):
        qml.CNOT(wires=[0, 1])
        qml.RY(t[2 + 2 * layer], wires=0)
        qml.RY(t[3 + 2 * layer], wires=1)
    return qml.state()


def state(t) -> np.ndarray:
    return np.asarray(_state(np.asarray(t)))


def energy(t) -> float:
    s = state(t)
    return float(np.real(np.vdot(s, HMAT @ s)))


def penalty(s, previous) -> float:
    return common.BETA * sum(abs(np.vdot(p, s)) ** 2 for p in previous)


def cost(t, previous) -> float:
    s = state(t)
    return float(np.real(np.vdot(s, HMAT @ s))) + penalty(s, previous)


def run_vqd(levels: int = 3):
    energies, states = [], []
    for k in range(levels):
        t = common.minimise(lambda x: cost(x, states), common.STARTS[k])
        energies.append(energy(t))
        states.append(state(t))
    return energies, states


if __name__ == "__main__":
    print(qml.draw(_state)(common.STARTS[0]))
    exact = common.eigenvalues()
    energies, states = run_vqd()
    print("level | VQD energy | exact    | max overlap with lower levels")
    for k, (e, s) in enumerate(zip(energies, states)):
        ov = max([abs(np.vdot(p, s)) ** 2 for p in states[:k]], default=0.0)
        print(f"  {k}   | {e:+.5f}   | {exact[k]:+.5f} | {ov:.2e}")

"""L6-04 VQE for a simple Hamiltonian (PennyLane). Same ansatz, energy and parameter-shift gradient descent
as qiskit_impl.py (PennyLane also has optimisers such as qml.GradientDescentOptimizer; not used, so all
frameworks follow the same path).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l6_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ENTANGLERS = [(0, 1)]
dev = qml.device("default.qubit", wires=2)
_OPS = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


def ansatz(t):
    qml.RY(t[0], wires=0)
    qml.RY(t[1], wires=1)
    for c, tgt in ENTANGLERS:
        qml.CNOT(wires=[c, tgt])
    qml.RY(t[2], wires=0)
    qml.RY(t[3], wires=1)


def _op(label):
    ops = [_OPS[ch](wires=k) for k, ch in enumerate(label) if ch != "I"]
    return qml.prod(*ops) if len(ops) > 1 else ops[0]


def energy_fn(terms=common.HEISENBERG):
    H = qml.Hamiltonian([c for c, _ in terms], [_op(p) for _, p in terms])

    @qml.qnode(dev)
    def node(t):
        ansatz(t)
        return qml.expval(H)

    return lambda t: float(node(np.asarray(t)))


@qml.qnode(dev)
def _state(t):
    ansatz(t)
    return qml.state()


def state(t) -> np.ndarray:
    return np.asarray(_state(np.asarray(t)))


def run_vqe(terms=common.HEISENBERG):
    return common.vqe(energy_fn(terms))


if __name__ == "__main__":
    print(qml.draw(_state)(common.START))
    for name, terms in (("Heisenberg XX+YY+ZZ", common.HEISENBERG), ("product Z0+Z1+0.5X0", common.PRODUCT)):
        t, h = run_vqe(terms)
        fid = abs(np.vdot(common.ground_state(terms), state(t))) ** 2
        print(f"{name}: E after steps 0/10/50/100 = " + ", ".join(f"{h[i]:+.4f}" for i in (0, 10, 50, 100))
              + f" | exact E0 = {common.ground_energy(terms):+.4f} | fidelity {fid:.6f}")

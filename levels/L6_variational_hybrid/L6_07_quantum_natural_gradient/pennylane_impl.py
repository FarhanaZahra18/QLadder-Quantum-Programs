"""L6-07 Quantum natural gradient (PennyLane). Same metric (from pi-shifted states) and update as
qiskit_impl.py. Cross-check: PennyLane's own qml.metric_tensor(..., approx=None) gives the same g.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml
from pennylane import numpy as pnp

_spec = importlib.util.spec_from_file_location("l6_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
_OPS = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}
dev = qml.device("default.qubit", wires=2)


def ansatz(t):
    qml.RY(t[0], wires=0)
    qml.RY(t[1], wires=1)
    qml.CNOT(wires=[0, 1])
    qml.RZ(t[2], wires=0)
    qml.RZ(t[3], wires=1)


def _op(label):
    ops = [_OPS[ch](wires=k) for k, ch in enumerate(label) if ch != "I"]
    return qml.prod(*ops) if len(ops) > 1 else ops[0]


H = qml.Hamiltonian([c for c, _ in common.TERMS], [_op(p) for _, p in common.TERMS])


@qml.qnode(dev)
def _energy(t):
    ansatz(t)
    return qml.expval(H)


@qml.qnode(dev)
def _state(t):
    ansatz(t)
    return qml.state()


def state(t) -> np.ndarray:
    return np.asarray(_state(np.asarray(t)))


def energy(t) -> float:
    return float(_energy(np.asarray(t)))


def metric(t) -> np.ndarray:
    return common.metric_from_states(state, t)


@qml.qnode(qml.device("default.qubit", wires=3))          # one spare wire for the metric's Hadamard tests
def _energy_aux(t):
    ansatz(t)
    return qml.expval(H)


def native_metric(t) -> np.ndarray:
    """PennyLane's built-in full metric tensor, for comparison."""
    return np.asarray(qml.metric_tensor(_energy_aux, approx=None, aux_wire=2)(pnp.array(t, requires_grad=True)))


def gradient(t) -> np.ndarray:
    return common.param_shift(energy, t)


def qng_direction(t) -> np.ndarray:
    return np.linalg.solve(metric(t) + common.LAM * np.eye(len(t)), gradient(t))


def run(method: str = "qng", start=common.START):
    direction = qng_direction if method == "qng" else gradient
    return common.descend(energy, direction, start)


if __name__ == "__main__":
    print(qml.draw(_energy)(common.START))
    print("metric g (by hand) vs qml.metric_tensor: max difference",
          f"{np.abs(metric(common.START) - native_metric(common.START)).max():.1e}")
    print("start            | method  | E after steps 0 / 5 / 10 / 20 / 40")
    for start, name in ((common.START, "generic    "), (common.NEAR_SINGULAR, "t0=t1=0.01 ")):
        for method in ("vanilla", "qng"):
            _, h = run(method, start)
            print(f"{name}      | {method:7} | " + " / ".join(f"{h[i]:+.4f}" for i in (0, 5, 10, 20, 40)))

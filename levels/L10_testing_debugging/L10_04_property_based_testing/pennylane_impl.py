"""L10-04 Property-based circuit testing (PennyLane).

The program under test on default.qubit; the round trip uses qml.adjoint of the same program. The properties are
in common.py; test_L10_04.py drives them with Hypothesis.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l10_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)


def program(theta, phi):
    qml.RY(theta, wires=0)
    qml.CNOT(wires=[0, 1])
    qml.RZ(phi, wires=1)


@qml.qnode(dev)
def _state(theta, phi):
    program(theta, phi)
    return qml.state()


@qml.qnode(dev)
def _round_trip(theta, phi):
    program(theta, phi)
    qml.adjoint(program)(theta, phi)
    return qml.state()


def state(theta, phi) -> np.ndarray:
    return np.asarray(_state(theta, phi))


def round_trip(theta, phi) -> np.ndarray:
    return np.asarray(_round_trip(theta, phi))


def check(prop, theta, phi) -> bool:
    return common.holds(prop, state(theta, phi), theta, phi, round_trip(theta, phi))


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    inputs = [(float(rng.uniform(0, 2 * np.pi)), float(rng.uniform(-np.pi, np.pi))) for _ in range(200)]
    for prop in common.PROPERTIES:
        print(f"{prop:<14} holds for {sum(check(prop, t, p) for t, p in inputs)} of {len(inputs)} random inputs")

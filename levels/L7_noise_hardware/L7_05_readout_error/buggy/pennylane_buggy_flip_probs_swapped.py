"""L7-05 BUGGY (pennylane): flip_probs_swapped.

The readout model swaps the two flip probabilities: 0 -> 1 happens with 8 % and 1 -> 0 with 2 %, the
opposite of the device spec. The channel is still valid, and calibration-based mitigation still recovers the
ideal distributions perfectly, because it measures whatever noise is really there. With equal flip
probabilities the swap has no effect at all.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=2)


def readout_kraus(p01=common.P01, p10=common.P10):
    return [np.diag([np.sqrt(1 - p10), np.sqrt(1 - p01)]),            # (and the no-flip part to match)
            np.array([[0, np.sqrt(p01)], [0, 0]]),            # BUG: flip probabilities swapped
            np.array([[0, 0], [np.sqrt(p10), 0]])]            # BUG: (1 -> 0 uses P01, 0 -> 1 uses P10)


def prepare(name: str):
    if name == "bell":
        qml.Hadamard(wires=0)
        qml.CNOT(wires=[0, 1])
    elif name == "ry":
        qml.RY(1.2, wires=0)
        qml.RY(0.8, wires=1)
    else:
        for q, b in enumerate(name):
            if b == "1":
                qml.PauliX(wires=q)


@qml.qnode(dev)
def _measure(name, p01, p10, noisy):
    prepare(name)
    if noisy:
        for q in (0, 1):
            qml.QubitChannel(readout_kraus(p01, p10), wires=q)
    return qml.probs(wires=[0, 1])


def measured_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    return np.asarray(_measure(name, p01, p10, True))


def ideal_probs(name: str) -> np.ndarray:
    return np.asarray(_measure(name, 0.0, 0.0, False))


def calibration_matrix(p01=common.P01, p10=common.P10) -> np.ndarray:
    return np.column_stack([measured_probs(b, p01, p10) for b in common.BASIS])


def mitigated_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    return common.mitigate(calibration_matrix(p01, p10), measured_probs(name, p01, p10))


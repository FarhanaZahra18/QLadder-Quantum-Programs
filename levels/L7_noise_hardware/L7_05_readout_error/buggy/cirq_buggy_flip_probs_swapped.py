"""L7-05 BUGGY (cirq): flip_probs_swapped.

The readout model swaps the two flip probabilities: 0 -> 1 happens with 8 % and 1 -> 0 with 2 %, the
opposite of the device spec. The channel is still valid, and calibration-based mitigation still recovers the
ideal distributions perfectly, because it measures whatever noise is really there. With equal flip
probabilities the swap has no effect at all.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def readout_kraus(p01=common.P01, p10=common.P10):
    return [np.diag([np.sqrt(1 - p10), np.sqrt(1 - p01)]),            # (and the no-flip part to match)
            np.array([[0, np.sqrt(p01)], [0, 0]]),            # BUG: flip probabilities swapped
            np.array([[0, 0], [np.sqrt(p10), 0]])]            # BUG: (1 -> 0 uses P01, 0 -> 1 uses P10)


def prepare(name: str):
    if name == "bell":
        return [cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1])]
    if name == "ry":
        return [cirq.ry(1.2).on(Q[0]), cirq.ry(0.8).on(Q[1])]
    return [cirq.X(Q[q]) for q, b in enumerate(name) if b == "1"]


def _probs(ops) -> np.ndarray:
    rho = SIM.simulate(cirq.Circuit(ops + [cirq.I(q) for q in Q]), qubit_order=Q).final_density_matrix
    return np.real(np.diag(rho))


def measured_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    channel = cirq.KrausChannel(readout_kraus(p01, p10), validate=True)
    return _probs(prepare(name) + [channel.on(q) for q in Q])


def ideal_probs(name: str) -> np.ndarray:
    return _probs(prepare(name))


def calibration_matrix(p01=common.P01, p10=common.P10) -> np.ndarray:
    return np.column_stack([measured_probs(b, p01, p10) for b in common.BASIS])


def mitigated_probs(name: str, p01=common.P01, p10=common.P10) -> np.ndarray:
    return common.mitigate(calibration_matrix(p01, p10), measured_probs(name, p01, p10))


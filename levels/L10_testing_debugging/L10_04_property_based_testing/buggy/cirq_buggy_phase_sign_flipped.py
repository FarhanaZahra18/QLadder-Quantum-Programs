"""L10-04 BUGGY (cirq): phase_sign_flipped.

The program applies RZ(-phi) instead of RZ(phi), so the relative phase is -phi. Norm, ZZ, probabilities and
<XX> (cos is even) are unchanged, and the round trip uses the same wrong circuit, so it returns |00> anyway.
Only a property that pins the full state (or an odd function of phi such as <XY>) catches it.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l10_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)


def build_circuit(theta=1.1, phi=0.7) -> cirq.Circuit:
    return cirq.Circuit([cirq.ry(theta).on(Q[0]), cirq.CNOT(Q[0], Q[1]), cirq.rz(-phi).on(Q[1])])   # BUG: sign of phi


def state(theta, phi) -> np.ndarray:
    return SIM.simulate(build_circuit(theta, phi), qubit_order=Q).final_state_vector


def round_trip(theta, phi) -> np.ndarray:
    c = build_circuit(theta, phi)
    return SIM.simulate(c + cirq.inverse(c), qubit_order=Q).final_state_vector


def check(prop, theta, phi) -> bool:
    return common.holds(prop, state(theta, phi), theta, phi, round_trip(theta, phi))

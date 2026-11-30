"""L10-04 Property-based circuit testing (Cirq).

The program under test with cirq.Simulator; the round trip appends cirq.inverse of the same circuit. The
properties are in common.py; test_L10_04.py drives them with Hypothesis.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l10_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)


def build_circuit(theta=1.1, phi=0.7) -> cirq.Circuit:
    return cirq.Circuit([cirq.ry(theta).on(Q[0]), cirq.CNOT(Q[0], Q[1]), cirq.rz(phi).on(Q[1])])


def state(theta, phi) -> np.ndarray:
    return SIM.simulate(build_circuit(theta, phi), qubit_order=Q).final_state_vector


def round_trip(theta, phi) -> np.ndarray:
    c = build_circuit(theta, phi)
    return SIM.simulate(c + cirq.inverse(c), qubit_order=Q).final_state_vector


def check(prop, theta, phi) -> bool:
    return common.holds(prop, state(theta, phi), theta, phi, round_trip(theta, phi))


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    inputs = [(float(rng.uniform(0, 2 * np.pi)), float(rng.uniform(-np.pi, np.pi))) for _ in range(200)]
    for prop in common.PROPERTIES:
        print(f"{prop:<14} holds for {sum(check(prop, t, p) for t, p in inputs)} of {len(inputs)} random inputs")

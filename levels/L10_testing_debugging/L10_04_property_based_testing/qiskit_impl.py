"""L10-04 Property-based circuit testing (Qiskit).

The program under test and its inverse (QuantumCircuit.inverse), simulated with Statevector. The properties
are in common.py; test_L10_04.py drives them with Hypothesis.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l10_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(theta=1.1, phi=0.7) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(theta, 0)
    qc.cx(0, 1)
    qc.rz(phi, 1)
    return qc


def state(theta, phi) -> np.ndarray:
    return Statevector(build_circuit(theta, phi).reverse_bits()).data   # q0-first


def round_trip(theta, phi) -> np.ndarray:
    qc = build_circuit(theta, phi)
    return Statevector(qc.compose(qc.inverse()).reverse_bits()).data


def check(prop, theta, phi) -> bool:
    return common.holds(prop, state(theta, phi), theta, phi, round_trip(theta, phi))


if __name__ == "__main__":
    print(build_circuit().draw())
    rng = np.random.default_rng(0)
    inputs = [(float(rng.uniform(0, 2 * np.pi)), float(rng.uniform(-np.pi, np.pi))) for _ in range(200)]
    for prop in common.PROPERTIES:
        print(f"{prop:<14} holds for {sum(check(prop, t, p) for t, p in inputs)} of {len(inputs)} random inputs")

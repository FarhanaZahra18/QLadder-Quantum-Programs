"""BUGGY VARIANT of L1-10 (Cirq).

Bug: Y and Z axes swapped when building the Bloch vector.
|0> lands on the y axis instead of the north pole.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
PREP = {"0": [], "1": [cirq.X], "+": [cirq.H], "-": [cirq.X, cirq.H],
        "+i": [cirq.H, cirq.S], "-i": [cirq.H, cirq.S**-1]}


def build_circuit(state: str = "+i") -> cirq.Circuit:
    return cirq.Circuit(*[g(Q) for g in PREP[state]], cirq.I(Q))


def _bloch(circuit: cirq.Circuit) -> np.ndarray:
    sv = cirq.Simulator().simulate(circuit).final_state_vector
    x, y, z = cirq.bloch_vector_from_state_vector(sv, index=0)
    return np.array([x, z, y], dtype=float)  # BUG: Y and Z swapped


def bloch_vector(state: str) -> np.ndarray:
    return _bloch(build_circuit(state))


def bloch_vector_angles(theta: float, phi: float) -> np.ndarray:
    return _bloch(cirq.Circuit(cirq.ry(theta)(Q), cirq.ZPowGate(exponent=phi / np.pi)(Q)))


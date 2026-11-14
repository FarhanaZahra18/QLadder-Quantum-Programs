"""BUGGY VARIANT of L1-06 (Cirq).

Bug: "X" is mapped to the Z gate (a typo in the lookup table).
Z|0> = |0>, so "X|0>" wrongly stays |0> instead of becoming |1>.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
GATES = {"X": cirq.Z,  # BUG: X mapped to the Z gate
          "Y": cirq.Y, "Z": cirq.Z}


def build_circuit(gate: str = "X", start: str = "0") -> cirq.Circuit:
    prep = {"0": [], "1": [cirq.X(Q)], "+": [cirq.H(Q)]}[start]
    return cirq.Circuit(*prep, GATES[gate](Q))


def apply(gate: str, start: str) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(gate, start)).final_state_vector


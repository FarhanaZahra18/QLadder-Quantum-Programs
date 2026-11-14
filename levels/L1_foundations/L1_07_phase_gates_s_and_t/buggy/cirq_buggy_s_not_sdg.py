"""BUGGY VARIANT of L1-07 (Cirq).

Bug: S-dagger is implemented as S (forgot the inverse / dagger).
Sdg|1> should be -i|1> but gives +i|1>. Probabilities are identical, so counts can't catch it.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
GATES = {"S": cirq.S, "Sdg": cirq.S,  # BUG: should be cirq.S**-1
          "T": cirq.T, "Tdg": cirq.T**-1}


def build_circuit(gate: str = "S", start: str = "+") -> cirq.Circuit:
    prep = {"0": [], "1": [cirq.X(Q)], "+": [cirq.H(Q)]}[start]
    return cirq.Circuit(*prep, GATES[gate](Q))


def apply(gate: str, start: str) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(gate, start)).final_state_vector


def probabilities(gate: str, start: str) -> np.ndarray:
    return np.abs(apply(gate, start)) ** 2


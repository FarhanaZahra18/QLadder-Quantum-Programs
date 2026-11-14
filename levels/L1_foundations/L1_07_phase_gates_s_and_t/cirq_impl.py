"""L1-07 Phase gates S and T (Cirq).

S: |1> -> i|1>,  T: |1> -> e^(i*pi/4)|1>.  S-dagger / T-dagger turn the other way.
Cirq writes inverses as powers: cirq.S**-1, cirq.T**-1.
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
GATES = {"S": cirq.S, "Sdg": cirq.S**-1, "T": cirq.T, "Tdg": cirq.T**-1}


def build_circuit(gate: str = "S", start: str = "+") -> cirq.Circuit:
    prep = {"0": [], "1": [cirq.X(Q)], "+": [cirq.H(Q)]}[start]
    return cirq.Circuit(*prep, GATES[gate](Q))


def apply(gate: str, start: str) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(gate, start)).final_state_vector


def probabilities(gate: str, start: str) -> np.ndarray:
    return np.abs(apply(gate, start)) ** 2


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for g in GATES:
        for s in ("0", "1", "+"):
            print(f"{g:>3}|{s}> = {apply(g, s)}   probabilities {probabilities(g, s)}")

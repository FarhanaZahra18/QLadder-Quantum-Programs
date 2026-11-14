"""L1-06 Pauli gates X, Y, Z (Cirq).

X flips the bit       (|0> <-> |1>)
Z flips the sign      (|1> -> -|1>, leaves |0> alone)
Y does both, with i   (Y = iXZ)
"""
import cirq
import numpy as np

Q = cirq.LineQubit(0)
GATES = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def build_circuit(gate: str = "X", start: str = "0") -> cirq.Circuit:
    prep = {"0": [], "1": [cirq.X(Q)], "+": [cirq.H(Q)]}[start]
    return cirq.Circuit(*prep, GATES[gate](Q))


def apply(gate: str, start: str) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(gate, start)).final_state_vector


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for g in GATES:
        for s in ("0", "1", "+"):
            print(f"{g}|{s}> = {apply(g, s)}")

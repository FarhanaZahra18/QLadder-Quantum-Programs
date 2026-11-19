"""L7-06 shared settings for transpiling to native gates on a device with limited connectivity.

Device: 3 qubits in a line, 0 - 1 - 2. Two-qubit gates are only allowed between neighbours.
Program: H on q0, Toffoli(q0, q1 -> q2), CNOT(q0 -> q2), RY(0.7) on q1.  (Toffoli and CNOT(0, 2) need q0 and q2
to interact, which the line does not allow directly.)
A correct compilation must
    1. use only the native gates of the target,
    2. put every two-qubit gate on a coupled pair,
    3. do the same thing as the original program (up to a global phase and the final qubit layout).
Native gate sets used here (each framework targets a different "device"):
    Qiskit (IBM style)      rz, sx, x, cx
    PennyLane               RX, RY, RZ, CNOT
    Cirq (Google style)     PhasedXZ, CZ
"""
COUPLING = [(0, 1), (1, 2)]
NATIVE = {"qiskit": {"rz", "sx", "x", "cx"},
          "pennylane": {"RX", "RY", "RZ", "CNOT", "GlobalPhase"},
          "cirq": {"PhasedXZGate", "CZPowGate"}}


def coupled(pairs) -> bool:
    allowed = {frozenset(e) for e in COUPLING}
    return all(frozenset(p) in allowed for p in pairs)

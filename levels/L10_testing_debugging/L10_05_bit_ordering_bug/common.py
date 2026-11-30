"""L10-05 shared data: bit ordering (endianness) of counts and state vectors.

The same physical result is written differently by each framework (2 qubits, q0 flipped to 1, q1 left at 0):
    Qiskit     counts key "01" (q1 q0: qubit 0 is the RIGHTMOST character), state index 1  (q0 = low bit)
    PennyLane  counts key "10" (wire 0 is the leftmost character),           state index 2  (wire 0 = high bit)
    Cirq       counts key "10" (in the order the qubits were measured),      state index 2  (first qubit = high bit)
Every analysis here works in one convention, q0 first ("10" = q0 is 1), and each impl converts its native keys
with to_q0_first. Symmetric results (|00>, |11>, Bell states) look the same either way, so they cannot reveal a
wrong conversion; a result that treats q0 and q1 differently can.
"""
import numpy as np

SHOTS = 2000
SEED = 4
STATES = {
    "x_on_q0": [("x", 0)],                                          # q0 = 1, q1 = 0
    "x_on_q1": [("x", 1)],
    "asymmetric": [("x", 0), ("ry", 0.6, 1)],                       # P(q0=1) = 1, P(q1=1) = sin^2(0.3)
    "zero": [],
    "both": [("x", 0), ("x", 1)],
    "bell": [("h", 0), ("cx", 0, 1)],
    "cx_from_q0": [("x", 0), ("cx", 0, 1)],                         # control q0: gives |11>
    "cx_from_q1": [("x", 1), ("cx", 0, 1)],                         # control q0 is 0: stays q1 = 1
}
SYMMETRIC = ("zero", "both", "bell", "cx_from_q0")
EXPECTED_MARGINALS = {                                              # (P(q0 = 1), P(q1 = 1))
    "x_on_q0": (1.0, 0.0), "x_on_q1": (0.0, 1.0), "asymmetric": (1.0, float(np.sin(0.3) ** 2)),
    "zero": (0.0, 0.0), "both": (1.0, 1.0), "bell": (0.5, 0.5), "cx_from_q0": (1.0, 1.0), "cx_from_q1": (0.0, 1.0),
}


def marginals(probs_q0_first: dict) -> tuple:
    """(P(q0 = 1), P(q1 = 1)) from probabilities keyed q0 first."""
    return (sum(p for k, p in probs_q0_first.items() if k[0] == "1"),
            sum(p for k, p in probs_q0_first.items() if k[1] == "1"))


def normalise(counts: dict) -> dict:
    n = sum(counts.values())
    return {k: v / n for k, v in counts.items()}

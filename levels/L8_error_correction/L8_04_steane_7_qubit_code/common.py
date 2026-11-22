"""L8-04 shared data: Steane's 7-qubit code, the smallest CSS code built from the classical Hamming code.

Stabiliser supports (0-indexed qubits) come from the Hamming parity checks: qubit i is column i + 1 in binary.
    {3, 4, 5, 6}  (bit 4)     {1, 2, 5, 6}  (bit 2)     {0, 2, 4, 6}  (bit 1)
Each support gives one X-type and one Z-type stabiliser (6 in total). A single X error on qubit q flips
exactly the Z-type stabilisers that contain q, and their bit values add up to q + 1 (likewise Z errors and
X-type stabilisers). So the syndrome is the qubit number in binary. Y = iXZ flips both.
Encoder (logical state RY(theta) on q2, logical X = X on {2, 4, 5}):
    RY(theta) q2, CNOT q2->q4, CNOT q2->q5,
    H on the pivot qubits 3, 1, 0 (each in only one support), CNOT from each pivot to the rest of its support.
Syndromes are read as stabiliser expectation values: exactly +1 or -1 for Pauli errors on a code state, so a
bit is 1 when the value is below -0.5 (a value near 0 would mean the operator is not a stabiliser).
"""
import math

N = 7
THETAS = (0.0, math.pi / 2, 1.2, math.pi)
ERRORS = ("x", "y", "z")
LOGICAL_X = (2, 4, 5)
PIVOTS = {3: (3, 4, 5, 6), 1: (1, 2, 5, 6), 0: (0, 2, 4, 6)}
WEIGHTS = (4, 2, 1)                                              # binary value of each support's syndrome bit


def decode_syndrome(bits) -> int | None:
    """Three syndrome bits (one per support, in WEIGHTS order) -> qubit index, or None."""
    value = sum(w for w, b in zip(WEIGHTS, bits) if b)
    return None if value == 0 else value - 1

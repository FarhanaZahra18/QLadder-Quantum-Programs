"""L8-02 shared data: the 3-qubit phase-flip code.

A Z error flips the sign between |+> and |->, the same way X flips |0> and |1>. So the phase-flip code is the
bit-flip code (L8-01) seen through Hadamard gates:
    encode     RY(theta) q0, CNOT q0->q1, CNOT q0->q2, then H on q0, q1, q2:   a|+++> + b|--->
    error      Z on at most one data qubit
    syndrome   H on the data (Z errors become X errors), parities into q3 = q0 XOR q1, q4 = q1 XOR q2
    correct    00 nothing, 10 X q0, 11 X q1, 01 X q2, then H on the data again
    decode     H on the data, CNOT q0->q2, CNOT q0->q1, RY(-theta) on q0: q0 must be |0>
The basis change (H on all data qubits) appears four times; forgetting it turns the code back into the
bit-flip code, which cannot see Z errors.
With independent Z flips of probability p the code fails only for 2 or 3 flips: 3 p^2 - 2 p^3.
When the code fails, the 3 data qubits end up with Z Z Z, which swaps |+++> and |--->: that acts as an X on the
encoded (a, b). So the failure rate is checked for theta = 0 (logical |0>), where it is fully visible.
"""
import itertools
import math

EXPECTED_SYNDROME = {None: "00", 0: "10", 1: "11", 2: "01"}
THETAS = (0.0, math.pi / 2, 1.2, math.pi)
PATTERNS = list(itertools.product([0, 1], repeat=3))


def pattern_probability(pattern, p: float) -> float:
    k = sum(pattern)
    return p ** k * (1 - p) ** (3 - k)


def logical_error_model(p: float) -> float:
    return 3 * p ** 2 - 2 * p ** 3


def logical_error(success, p: float, theta: float = 0.0) -> float:
    return float(sum(pattern_probability(pat, p) * (1 - success(theta, [q for q in range(3) if pat[q]]))
                     for pat in PATTERNS))

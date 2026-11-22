"""L8-03 shared data: Shor's 9-qubit code.

Two codes nested:  outer = phase-flip code over three blocks (q0, q3, q6), inner = bit-flip code inside each
block (q0 q1 q2, q3 q4 q5, q6 q7 q8).
    encode   outer first: CNOT q0->q3, q0->q6, H on q0, q3, q6;  then inner: CNOT q_b -> q_b+1, q_b+2 per block
    decode   the exact reverse, using Toffolis instead of plain CNOTs at the two majority votes:
             inner decode per block: CNOT q_b->q_b+1, q_b->q_b+2, Toffoli(q_b+1, q_b+2 -> q_b)   (fixes an X)
             outer decode: H on q0, q3, q6, CNOT q0->q3, q0->q6, Toffoli(q3, q6 -> q0)          (fixes a Z)
The majority votes correct the error without ancillas or measurement: any single-qubit error on any of the
9 qubits (X, Y, Z or any unitary) is corrected.  Logical state RY(theta)|0> on q0; success = P(q0 = 0)
after decoding and RY(-theta).
"""
import math

import numpy as np

N = 9
BLOCKS = (0, 3, 6)
THETAS = (0.0, math.pi / 2, 1.2, math.pi)
ERRORS = ("x", "y", "z")
RANDOM_U = (0.7, -1.1, 2.3)                                      # an arbitrary one-qubit unitary U(theta, phi, lam)


def u3(theta, phi, lam) -> np.ndarray:
    return np.array([[np.cos(theta / 2), -np.exp(1j * lam) * np.sin(theta / 2)],
                     [np.exp(1j * phi) * np.sin(theta / 2), np.exp(1j * (phi + lam)) * np.cos(theta / 2)]])

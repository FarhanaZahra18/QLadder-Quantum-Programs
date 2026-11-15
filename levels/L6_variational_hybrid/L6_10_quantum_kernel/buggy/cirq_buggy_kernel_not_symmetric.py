"""L6-10 BUGGY (cirq): kernel_not_symmetric.

When mirroring the upper triangle, a typo writes K[j, i] = K[j, i], so the lower triangle stays 0.
The diagonal is still 1, every entry is still in [0, 1], the test kernel is still right, and training
accuracy is even perfect. Its eigenvalues are all 1 (it is triangular). But K is not symmetric and test
accuracy drops.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)


def feature_map(x):
    ops = []
    for _ in range(common.REPS):
        ops += [cirq.H(Q[0]), cirq.H(Q[1]), cirq.rz(2 * x[0]).on(Q[0]), cirq.rz(2 * x[1]).on(Q[1]),
                cirq.CNOT(Q[0], Q[1]), cirq.rz(2 * (np.pi - x[0]) * (np.pi - x[1])).on(Q[1]), cirq.CNOT(Q[0], Q[1])]
    return ops


def kernel_circuit(a, b) -> cirq.Circuit:
    return cirq.Circuit(feature_map(a) + list(cirq.inverse(feature_map(b))))


def kernel(a, b) -> float:
    return float(abs(SIM.simulate(kernel_circuit(a, b), qubit_order=Q).final_state_vector[0]) ** 2)


def train_kernel(xs) -> np.ndarray:
    n = len(xs)
    K = np.zeros((n, n))
    for i in range(n):
        for j in range(i, n):
            K[i, j] = kernel(xs[i], xs[j])
            K[j, i] = K[j, i]                 # BUG: typo, the lower triangle is never filled (stays 0)
    return K


def cross_kernel(xs, train) -> np.ndarray:
    return np.array([[kernel(a, b) for b in train] for a in xs])


def run():
    K = train_kernel(common.TRAIN_X)
    K_test = cross_kernel(common.TEST_X, common.TRAIN_X)
    alpha = common.fit(K, common.TRAIN_Y)
    return K, K_test, common.accuracy(K, alpha, common.TRAIN_Y), common.accuracy(K_test, alpha, common.TEST_Y)


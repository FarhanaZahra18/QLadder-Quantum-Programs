"""L6-10 Quantum kernel (Cirq). Same feature map, kernel and classifier as qiskit_impl.py.
Compute-uncompute: feature_map(a) + cirq.inverse(feature_map(b)); P(00) from the final state.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_10_common", Path(__file__).parent / "common.py")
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
            K[j, i] = K[i, j]
    return K


def cross_kernel(xs, train) -> np.ndarray:
    return np.array([[kernel(a, b) for b in train] for a in xs])


def run():
    K = train_kernel(common.TRAIN_X)
    K_test = cross_kernel(common.TEST_X, common.TRAIN_X)
    alpha = common.fit(K, common.TRAIN_Y)
    return K, K_test, common.accuracy(K, alpha, common.TRAIN_Y), common.accuracy(K_test, alpha, common.TEST_Y)


if __name__ == "__main__":
    print(kernel_circuit(common.TRAIN_X[0], common.TRAIN_X[1]))
    K, K_test, acc_tr, acc_te = run()
    print("training kernel, first 4 x 4 block:\n", np.round(K[:4, :4], 3))
    print(f"symmetric: {np.allclose(K, K.T)} | diagonal all 1: {np.allclose(np.diag(K), 1)}")
    print(f"kernel ridge (lambda = {common.LAM}): train accuracy {acc_tr:.2f} | test accuracy {acc_te:.2f}")

"""L6-10 Quantum kernel (Qiskit).

1. Map each data point x into a 2-qubit state |phi(x)> with the ZZ feature map U(x).
2. Kernel entry k(x, x') = |<phi(x')|phi(x)>|^2, measured as P(00) of U(x) followed by U(x')^dagger.
3. Train a classical kernel ridge classifier on the 20 x 20 training kernel; test on 20 new points.
The training kernel is symmetric, so only the upper triangle is computed and then mirrored.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def feature_map(x) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for _ in range(common.REPS):
        qc.h([0, 1])
        qc.rz(2 * x[0], 0)
        qc.rz(2 * x[1], 1)
        qc.cx(0, 1)
        qc.rz(2 * (np.pi - x[0]) * (np.pi - x[1]), 1)
        qc.cx(0, 1)
    return qc


def kernel_circuit(a, b) -> QuantumCircuit:
    qc = feature_map(a)
    qc.compose(feature_map(b).inverse(), inplace=True)
    return qc


def build_circuit():
    return kernel_circuit(common.TRAIN_X[0], common.TRAIN_X[1])


def kernel(a, b) -> float:
    return float(Statevector.from_instruction(kernel_circuit(a, b)).probabilities()[0])     # P(00)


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
    print(build_circuit().draw(fold=-1))
    K, K_test, acc_tr, acc_te = run()
    print("training kernel, first 4 x 4 block:\n", np.round(K[:4, :4], 3))
    print(f"symmetric: {np.allclose(K, K.T)} | diagonal all 1: {np.allclose(np.diag(K), 1)} | "
          f"smallest eigenvalue {np.linalg.eigvalsh((K + K.T) / 2)[0]:+.2e} (>= -1e-9: positive semi-definite)")
    print(f"kernel ridge (lambda = {common.LAM}): train accuracy {acc_tr:.2f} | test accuracy {acc_te:.2f}")

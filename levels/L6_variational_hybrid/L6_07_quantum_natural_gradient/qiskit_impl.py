"""L6-07 Quantum natural gradient (Qiskit).

Plain gradient descent treats every parameter direction as equally "long". The quantum natural gradient
rescales the gradient with the Fubini-Study metric g (how much the STATE changes per unit of each angle):
    step = (g + lam I)^-1 grad
The metric comes from statevectors: |d_i psi> = |psi(t + pi e_i)> / 2. Compare QNG with vanilla descent.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
H = SparsePauliOp.from_list([(p[::-1], c) for c, p in common.TERMS])


def ansatz(t) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(t[0], 0)
    qc.ry(t[1], 1)
    qc.cx(0, 1)
    qc.rz(t[2], 0)
    qc.rz(t[3], 1)
    return qc


def build_circuit(t=common.START) -> QuantumCircuit:
    return ansatz(t)


def state(t) -> np.ndarray:
    return Statevector.from_instruction(ansatz(t)).reverse_qargs().data


def energy(t) -> float:
    return float(np.real(Statevector.from_instruction(ansatz(t)).expectation_value(H)))


def metric(t) -> np.ndarray:
    return common.metric_from_states(state, t)


def gradient(t) -> np.ndarray:
    return common.param_shift(energy, t)


def qng_direction(t) -> np.ndarray:
    return np.linalg.solve(metric(t) + common.LAM * np.eye(len(t)), gradient(t))


def run(method: str = "qng", start=common.START):
    direction = qng_direction if method == "qng" else gradient
    return common.descend(energy, direction, start)


if __name__ == "__main__":
    print(ansatz(common.START).draw())
    print("H = 0.8 X0 + 0.6 X1 + 0.3 Z0Z1, exact E0 =", round(common.ground_energy(), 6))
    print("metric g at the start:\n", np.round(metric(common.START), 4) + 0.0)
    print("metric g at t0 = t1 = 0 (singular):\n", np.round(metric(common.SINGULAR), 4) + 0.0)
    print("smallest eigenvalue of g at t0 = t1 = 0.01:", f"{np.linalg.eigvalsh(metric(common.NEAR_SINGULAR))[0]:.2e}")
    print("first QNG step there (lr x direction):", np.round(common.LR * qng_direction(common.NEAR_SINGULAR), 3))
    print("start            | method  | E after steps 0 / 5 / 10 / 20 / 40")
    for start, name in ((common.START, "generic    "), (common.NEAR_SINGULAR, "t0=t1=0.01 ")):
        for method in ("vanilla", "qng"):
            _, h = run(method, start)
            print(f"{name}      | {method:7} | " + " / ".join(f"{h[i]:+.4f}" for i in (0, 5, 10, 20, 40)))

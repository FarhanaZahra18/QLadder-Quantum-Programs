"""L6-14 Quantum autoencoder (Cirq). Same encoder, training and decoding as qiskit_impl.py.
Decoder: cirq.inverse(encoder(t, decode qubits)), with q2 a fresh |0>.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_14_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DECODE_WIRES = (0, 2)
Q = cirq.LineQubit.range(3)
SIM = cirq.Simulator(dtype=np.complex128)


def prepare(a):
    return [cirq.ry(2 * a).on(Q[0]), cirq.CNOT(Q[0], Q[1])]


def encoder(t, wires=(0, 1)):
    q0, q1 = Q[wires[0]], Q[wires[1]]
    return [cirq.ry(t[0]).on(q0), cirq.ry(t[1]).on(q1), cirq.CNOT(q0, q1), cirq.ry(t[2]).on(q0), cirq.ry(t[3]).on(q1)]


def _state(ops) -> np.ndarray:
    return SIM.simulate(cirq.Circuit(ops + [cirq.I(q) for q in Q]), qubit_order=Q).final_state_vector


def trash_p0(t, a) -> float:
    s = _state(prepare(a) + encoder(t)).reshape(2, 2, 2)
    return float(np.sum(np.abs(s[:, 0, :]) ** 2))


def autoencoder(t, a) -> cirq.Circuit:
    return cirq.Circuit(prepare(a) + encoder(t) + list(cirq.inverse(encoder(t, DECODE_WIRES))))


def reconstruction_fidelity(t, a) -> float:
    s = _state(prepare(a) + encoder(t) + list(cirq.inverse(encoder(t, DECODE_WIRES))))
    return common.reduced_fidelity(s, common.psi(a), keep=DECODE_WIRES)


def run():
    return common.train(trash_p0)


if __name__ == "__main__":
    print(autoencoder(common.T0, common.TRAIN_A[0]))
    t, hist = run()
    print("training cost at steps 0 / 10 / 30 / 60:", " / ".join(f"{hist[i]:.5f}" for i in (0, 10, 30, 60)))
    for a in list(common.TRAIN_A) + list(common.TEST_A):
        print(f"a = {a:.2f}: reconstruction fidelity {reconstruction_fidelity(t, a):.5f} | untrained "
              f"{reconstruction_fidelity(common.T0, a):.5f}")

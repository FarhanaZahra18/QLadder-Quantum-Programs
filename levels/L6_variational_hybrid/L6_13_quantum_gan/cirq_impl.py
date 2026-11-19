"""L6-13 Quantum GAN (Cirq). Same generator, discriminator and training as qiskit_impl.py.
Discriminator: cirq.ry(phi_x).on(q2).controlled_by(q0, q1, control_values=bits of x).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_13_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(3)
SIM = cirq.Simulator(dtype=np.complex128)


def generator(t):
    return [cirq.ry(t[0]).on(Q[0]), cirq.ry(t[1]).on(Q[1]), cirq.CNOT(Q[0], Q[1]),
            cirq.ry(t[2]).on(Q[0]), cirq.ry(t[3]).on(Q[1])]


def discriminator(phi):
    return [cirq.ry(a).on(Q[2]).controlled_by(Q[0], Q[1], control_values=[int(b) for b in x])
            for x, a in zip(common.OUTCOMES, phi)]


def _probs(ops) -> np.ndarray:
    return np.abs(SIM.simulate(cirq.Circuit(ops), qubit_order=Q).final_state_vector) ** 2


def gen_probs(t) -> np.ndarray:
    p = _probs(generator(t) + [cirq.I(Q[2])]).reshape(4, 2)
    return p.sum(axis=1)


def d_values(phi) -> np.ndarray:
    """D(x) for all 4 outcomes from one circuit (H H on the inputs): P(x, q2 = 1) = D(x) / 4."""
    return 4 * _probs([cirq.H(Q[0]), cirq.H(Q[1])] + discriminator(phi)).reshape(4, 2)[:, 1]


def fake_score(t, phi) -> float:
    return float(_probs(generator(t) + discriminator(phi)).reshape(4, 2)[:, 1].sum())


def generator_step(t, d):
    grad = common.shift_grad(gen_probs, t) @ np.log(d)
    new_t = t + common.LR_G * grad
    return new_t


def run():
    return common.train(gen_probs, d_values, generator_step)


if __name__ == "__main__":
    print(cirq.Circuit(generator(common.T0) + discriminator(common.PHI0)))
    t, phi, hist = run()
    print("KL at steps 1 / 11 / 51 / 100:", " / ".join(f"{hist[i][0]:.5f}" for i in (0, 10, 50, 99)))
    print("generated :", np.round(gen_probs(t), 4).tolist())
    print("D(x)      :", np.round(d_values(phi), 4).tolist())

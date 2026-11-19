"""L6-14 BUGGY (cirq): trash_not_reset.

The decoder acts on the latent qubit q0 and the OLD trash qubit q1 instead of a fresh |0>. Then
U^dagger exactly undoes U, so the "reconstruction" is perfect for any encoder, trained or not, because the
information in the trash qubit was never thrown away. Nothing was compressed.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_14_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DECODE_WIRES = (0, 1)                 # BUG: decode onto the old trash qubit q1, which was never reset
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


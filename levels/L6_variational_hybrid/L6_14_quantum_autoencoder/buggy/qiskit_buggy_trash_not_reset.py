"""L6-14 BUGGY (qiskit): trash_not_reset.

The decoder acts on the latent qubit q0 and the OLD trash qubit q1 instead of a fresh |0>. Then
U^dagger exactly undoes U, so the "reconstruction" is perfect for any encoder, trained or not, because the
information in the trash qubit was never thrown away. Nothing was compressed.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_14_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DECODE_WIRES = (0, 1)                 # BUG: decode onto the old trash qubit q1, which was never reset


def prepare(qc, a):
    qc.ry(2 * a, 0)
    qc.cx(0, 1)


def encoder(t) -> QuantumCircuit:
    qc = QuantumCircuit(2, name="U")
    qc.ry(t[0], 0)
    qc.ry(t[1], 1)
    qc.cx(0, 1)
    qc.ry(t[2], 0)
    qc.ry(t[3], 1)
    return qc


def trash_p0(t, a) -> float:
    qc = QuantumCircuit(2)
    prepare(qc, a)
    qc.compose(encoder(t), inplace=True)
    return float(Statevector.from_instruction(qc).probabilities([1])[0])


def autoencoder(t, a) -> QuantumCircuit:
    qc = QuantumCircuit(3)
    prepare(qc, a)
    qc.compose(encoder(t), qubits=[0, 1], inplace=True)
    qc.barrier()
    qc.compose(encoder(t).inverse(), qubits=list(DECODE_WIRES), inplace=True)
    return qc


def build_circuit():
    return autoencoder(common.T0, common.TRAIN_A[0])


def reconstruction_fidelity(t, a) -> float:
    state = Statevector.from_instruction(autoencoder(t, a)).reverse_qargs().data
    return common.reduced_fidelity(state, common.psi(a), keep=DECODE_WIRES)


def run():
    return common.train(trash_p0)


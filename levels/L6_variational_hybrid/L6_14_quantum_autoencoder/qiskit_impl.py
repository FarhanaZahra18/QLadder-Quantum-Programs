"""L6-14 Quantum autoencoder (Qiskit).

Compress the 2-qubit states cos(a)|00> + sin(a)|11> into 1 qubit:
  encode : U(t) on (q0, q1); train t so the trash qubit q1 ends in |0> for every training state
  decode : U(t)^dagger on (q0, q2) with a fresh q2 = |0>  (the trash q1 is thrown away, i.e. reset)
  check  : fidelity of the reconstructed (q0, q2) state with the original input
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_14_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
DECODE_WIRES = (0, 2)                 # latent q0 + fresh q2: the trash q1 is not reused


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


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    t, hist = run()
    print("training cost 1 - P(trash = 0) at steps 0 / 10 / 30 / 60:", " / ".join(f"{hist[i]:.5f}" for i in (0, 10, 30, 60)))
    print("a     | P(trash=0) | reconstruction fidelity | untrained encoder")
    for a in list(common.TRAIN_A) + list(common.TEST_A):
        tag = "train" if a in common.TRAIN_A else "test "
        print(f"{a:.2f} {tag} | {trash_p0(t, a):.5f}    | {reconstruction_fidelity(t, a):.5f}                 | "
              f"{reconstruction_fidelity(common.T0, a):.5f}")

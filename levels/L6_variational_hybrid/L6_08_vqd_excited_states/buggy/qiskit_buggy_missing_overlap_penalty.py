"""L6-08 BUGGY (qiskit): missing_overlap_penalty.

The overlap penalty is dropped, so every "excited" level is just VQE again from a different start.
The results are still real eigenvalues of H, and still >= E0, so those checks pass. But each level
falls back to the ground state (overlap about 1 with level 0).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l6_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
H = SparsePauliOp.from_list([(p[::-1], c) for c, p in common.TERMS])


def ansatz(t) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.ry(t[0], 0)
    qc.ry(t[1], 1)
    for layer in range(common.LAYERS):
        qc.cx(0, 1)
        qc.ry(t[2 + 2 * layer], 0)
        qc.ry(t[3 + 2 * layer], 1)
    return qc


def build_circuit(t=common.STARTS[0]) -> QuantumCircuit:
    return ansatz(t)


def state(t) -> np.ndarray:
    return Statevector.from_instruction(ansatz(t)).reverse_qargs().data


def energy(t) -> float:
    return float(np.real(Statevector.from_instruction(ansatz(t)).expectation_value(H)))


def penalty(s, previous) -> float:
    return 0.0                       # BUG: overlap penalty left out, so every level is plain VQE


def cost(t, previous) -> float:
    sv = Statevector.from_instruction(ansatz(t))
    return float(np.real(sv.expectation_value(H))) + penalty(sv.reverse_qargs().data, previous)


def run_vqd(levels: int = 3):
    """Returns (energies, states) for levels 0, 1, ..."""
    energies, states = [], []
    for k in range(levels):
        t = common.minimise(lambda x: cost(x, states), common.STARTS[k])
        energies.append(energy(t))
        states.append(state(t))
    return energies, states


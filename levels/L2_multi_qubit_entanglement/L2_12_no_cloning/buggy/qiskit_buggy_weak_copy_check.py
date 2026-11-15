"""BUGGY VARIANT of L2-12 (Qiskit).

Bug: the copy CHECK only compares Z-basis measurement probabilities of each qubit.
For |+>, the original is 50/50 and both "copies" are 50/50, so it wrongly reports "copied!".
A test oracle that looks at too little evidence "proves" something impossible.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l2_12_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

PREP = {"0": [], "1": ["x"], "+": ["h"], "-": ["x", "h"], "+i": ["h", "s"]}
STATES = list(PREP)


def _prep(qc: QuantumCircuit, state: str, q: int) -> None:
    for g in PREP[state]:
        getattr(qc, g)(q)


def build_circuit(state: str = "+") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    _prep(qc, state, 0)   # the state to copy, on qubit 0
    qc.barrier()
    qc.cx(0, 1)           # the "copier": qubit 1 starts blank (|0>)
    return qc


def clone_attempt(state: str) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(state)).reverse_qargs().data


def perfect_copy(state: str) -> np.ndarray:
    """What two real copies would look like: |psi>|psi>."""
    qc = QuantumCircuit(2)
    _prep(qc, state, 0)
    _prep(qc, state, 1)
    return Statevector.from_instruction(qc).reverse_qargs().data


def is_perfect_copy(state: str) -> bool:
    # BUG: only compares per-qubit Z probabilities, should compare full states (fidelity)
    return np.allclose(common.z_marginals(clone_attempt(state)), common.z_marginals(perfect_copy(state)), atol=1e-6)


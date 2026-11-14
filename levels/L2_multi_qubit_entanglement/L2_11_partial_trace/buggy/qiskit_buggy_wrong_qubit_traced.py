"""BUGGY VARIANT of L2-11 (Qiskit).

Bug: traces out the wrong qubit. The code passes the qubit to KEEP to partial_trace(), which expects the qubit to REMOVE.
Invisible on a Bell state (both halves look the same: I/2), caught on |+>|0>: you get |0><0| instead of |+><+|.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace

_spec = importlib.util.spec_from_file_location("l2_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(state: str = "bell") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    if state == "bell":
        qc.cx(0, 1)  # entangle; without this it's the product state |+>|0>
    return qc


def reduced(state: str, keep: int) -> np.ndarray:
    """Density matrix of qubit `keep` alone."""
    sv = Statevector.from_instruction(build_circuit(state))
    return partial_trace(sv, [keep]).data  # BUG: Qiskit's argument is the qubit to REMOVE, not keep


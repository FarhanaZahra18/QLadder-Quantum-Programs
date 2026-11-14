"""BUGGY VARIANT of L1-11 (Qiskit).

Bug: the test oracle compares statevectors with plain equality (np.allclose).
It says |+> and e^(i*pi/4)|+> are different states, but they are physically identical.
A "false alarm" oracle: it would fail correct quantum programs.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l1_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

STATES = ("plus", "plus_global", "plus_relative")


def build_circuit(kind: str = "plus_global") -> QuantumCircuit:
    qc = QuantumCircuit(1)
    qc.h(0)
    if kind == "plus_global":
        qc.global_phase = np.pi / 4  # multiplies the whole state by e^(i*pi/4)
    elif kind == "plus_relative":
        qc.p(np.pi / 2, 0)           # multiplies only the |1> part by e^(i*pi/2) = i
    return qc


def state(kind: str) -> np.ndarray:
    return Statevector.from_instruction(build_circuit(kind)).data


def same_physical_state(a: np.ndarray, b: np.ndarray) -> bool:
    return bool(np.allclose(a, b, atol=1e-6))  # BUG: ignores that global phase is unobservable



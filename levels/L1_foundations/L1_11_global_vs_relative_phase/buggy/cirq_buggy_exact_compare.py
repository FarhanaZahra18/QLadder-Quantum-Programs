"""BUGGY VARIANT of L1-11 (Cirq).

Bug: the test oracle compares statevectors with plain equality (np.allclose).
It says |+> and e^(i*pi/4)|+> are different states, but they are physically identical.
A "false alarm" oracle: it would fail correct quantum programs.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l1_11_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit(0)
STATES = ("plus", "plus_global", "plus_relative")


def build_circuit(kind: str = "plus_global") -> cirq.Circuit:
    c = cirq.Circuit(cirq.H(Q))
    if kind == "plus_global":
        c.append(cirq.global_phase_operation(np.exp(1j * np.pi / 4)))  # whole state times e^(i*pi/4)
    elif kind == "plus_relative":
        c.append(cirq.ZPowGate(exponent=0.5)(Q))                         # only |1> part times i
    return c


def state(kind: str) -> np.ndarray:
    return cirq.Simulator().simulate(build_circuit(kind)).final_state_vector


def same_physical_state(a: np.ndarray, b: np.ndarray) -> bool:
    return bool(np.allclose(a, b, atol=1e-6))  # BUG: ignores that global phase is unobservable



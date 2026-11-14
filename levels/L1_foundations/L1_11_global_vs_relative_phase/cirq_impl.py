"""L1-11 Global vs relative phase (Cirq).

Cirq adds a global phase with cirq.global_phase_operation(e^(i*phi)).
Cirq also has a built-in check: cirq.equal_up_to_global_phase(a, b).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l1_11_common", Path(__file__).with_name("common.py"))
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
    return bool(cirq.equal_up_to_global_phase(a, b, atol=1e-6))


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    ref = state("plus")
    for k in STATES:
        sv = state(k)
        print(f"{k:<14} sv={sv}  bloch={common.bloch(sv)}  X-basis probs={common.probs_x_basis(sv)}"
              f"  equal arrays? {np.allclose(sv, ref)!s:<5}  same physical state? {same_physical_state(sv, ref)}")

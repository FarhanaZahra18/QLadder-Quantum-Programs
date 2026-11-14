"""L1-11 Global vs relative phase (Qiskit).

global   : the WHOLE state times e^(i*phi)     -> physically the same state, no measurement can tell
relative : only the |1> part times e^(i*phi)  -> a different state (different Bloch point, different results)
We compare three states:
  plus           |+>
  plus_global    e^(i*pi/4)|+>              (global phase)
  plus_relative  (|0> + i|1>)/sqrt(2) = |+i>  (relative phase pi/2)
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l1_11_common", Path(__file__).with_name("common.py"))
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
    return common.same_physical_state(a, b)


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    ref = state("plus")
    for k in STATES:
        sv = state(k)
        print(f"{k:<14} sv={sv}  bloch={common.bloch(sv)}  X-basis probs={common.probs_x_basis(sv)}"
              f"  equal arrays? {np.allclose(sv, ref)!s:<5}  same physical state? {same_physical_state(sv, ref)}")

"""L2-12 No-cloning demo (Qiskit).

Try to copy qubit 0 onto a blank qubit 1 with a CNOT:
    |0>|0> -> |0>|0>   copy OK
    |1>|0> -> |1>|1>   copy OK
    |+>|0> -> (|00> + |11>)/sqrt(2)   NOT |+>|+> : you get a Bell state, not two copies
The no-cloning theorem: NO circuit can copy an unknown quantum state. CNOT "copies" basis states only.
States are qubit-0-first.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l2_12_common", Path(__file__).with_name("common.py"))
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
    return common.fidelity(clone_attempt(state), perfect_copy(state)) > 1 - 1e-6


if __name__ == "__main__":
    print(build_circuit("+").draw())
    for s in STATES:
        f = common.fidelity(clone_attempt(s), perfect_copy(s))
        print(f"copy |{s}>:  fidelity with |{s}>|{s}> = {f:.2f}  ->  {'copied' if is_perfect_copy(s) else 'FAILED'}")

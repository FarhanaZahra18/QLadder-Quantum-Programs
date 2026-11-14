"""L2-11 Partial trace: one qubit of an entangled pair (Qiskit).

What does qubit 0 of a Bell pair look like ON ITS OWN? We "trace out" (ignore) qubit 1
and get a 2x2 DENSITY MATRIX for qubit 0.
  Bell |Phi+>      -> qubit 0 alone = I/2: maximally MIXED (purity 0.5, Bloch vector at the centre)
  product |+>|0>   -> qubit 0 alone = |+><+|: PURE (purity 1, Bloch vector on the surface)
In an entangled state, the information is in the correlation, not in either qubit.

!! Qiskit's partial_trace(state, qargs) takes the qubits to REMOVE. (PennyLane and Cirq take the ones to KEEP.)
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector, partial_trace

_spec = importlib.util.spec_from_file_location("l2_11_common", Path(__file__).with_name("common.py"))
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
    return partial_trace(sv, [1 - keep]).data  # trace OUT the other qubit


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    for s in ("bell", "product"):
        rho = reduced(s, keep=0)
        print(f"{s:<8} qubit 0 alone:\n{rho.real}\n  purity = {common.purity(rho):.2f}   Bloch = {common.bloch(rho)}")

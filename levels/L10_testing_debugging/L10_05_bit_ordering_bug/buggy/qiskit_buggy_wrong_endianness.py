"""L10-05 BUGGY (qiskit): wrong_endianness.

The conversion keeps Qiskit's native keys (q0 on the right) as if they were q0 first, so q0 and q1 trade places in every analysis. Symmetric results (|00>, |11>, Bell states)
are unchanged and pass every check; a result that treats the qubits differently (X on q0 only) is read backwards.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l10_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def to_q0_first(native_key: str) -> str:
    return native_key                                             # BUG: Qiskit keys used as if q0 were leftmost


def build_circuit(name="asymmetric") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.STATES[name]:
        getattr(qc, op[0])(*op[1:])
    qc.measure_all()
    return qc


def native_counts(name, shots=common.SHOTS, seed=common.SEED) -> dict:
    qc = build_circuit(name)
    qc.remove_final_measurements()
    sv = Statevector(qc)
    sv.seed(seed)
    return {str(k): int(v) for k, v in sv.sample_counts(shots).items()}


def native_state(name) -> np.ndarray:
    qc = build_circuit(name)
    qc.remove_final_measurements()
    return Statevector(qc).data                                    # index bit k = qubit k


def counts_q0_first(name) -> dict:
    return {to_q0_first(k): v for k, v in native_counts(name).items()}


def state_probs_q0_first(name) -> dict:
    p = np.abs(native_state(name)) ** 2
    return {to_q0_first(format(i, "02b")): float(pi) for i, pi in enumerate(p) if pi > 1e-12}

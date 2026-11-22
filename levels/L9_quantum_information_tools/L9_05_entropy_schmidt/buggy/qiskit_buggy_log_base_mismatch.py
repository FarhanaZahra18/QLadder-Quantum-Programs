"""L9-05 BUGGY (qiskit): log_base_mismatch.

The entropy uses the natural log, so it is in nats: every value is ln 2 = 0.693 times the value in bits.
Zero stays zero and the ordering of states is unchanged.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector, entropy as qiskit_entropy, partial_trace

_spec = importlib.util.spec_from_file_location("l9_05_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(name="generic") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.STATES[name]:
        getattr(qc, op[0])(*op[1:])
    return qc


def state(name) -> np.ndarray:
    return Statevector(build_circuit(name).reverse_bits()).data   # q0-first


def reduced(name, keep: int) -> np.ndarray:
    """Density matrix of qubit `keep` (0 or 1) after tracing out the other."""
    return partial_trace(Statevector(build_circuit(name)), [1 - keep]).data


def entropy(rho: np.ndarray) -> float:
    w = np.linalg.eigvalsh(rho)
    w = w[w > 1e-15]
    return max(0.0, float(-np.sum(w * np.log(w))))                # BUG: natural log, result in nats not bits


def library_entropy(rho: np.ndarray) -> float:
    return float(qiskit_entropy(DensityMatrix(rho)))


def entanglement_entropy(name, keep=0) -> float:
    return entropy(reduced(name, keep))

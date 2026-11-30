"""L10-03 Circuit equivalence checking (Qiskit).

Unitaries from qiskit.quantum_info.Operator (q0-first after reverse_bits), compared up to a global phase with
|Tr(U^dagger V)| = d, and cross-checked with Operator.equiv, which also ignores global phase.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l10_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def equivalent(u: np.ndarray, v: np.ndarray, atol=1e-9) -> bool:
    """True if v = e^(i a) u for some a."""
    return bool(abs(abs(np.trace(u.conj().T @ v)) - u.shape[0]) < atol)


def global_phase(u, v) -> float:
    return float(np.angle(np.trace(u.conj().T @ v)))


def build_circuit(ops=None) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    for op in common.TOFFOLI if ops is None else ops:
        getattr(qc, op[0])(*op[1:])
    return qc


def unitary(ops) -> np.ndarray:
    return Operator(build_circuit(ops).reverse_bits()).data       # q0-first


def library_equiv(ops_a, ops_b) -> bool:
    return bool(Operator(build_circuit(ops_a)).equiv(Operator(build_circuit(ops_b))))


def check(name) -> bool:
    a, b, _, _ = common.PAIRS[name]
    return equivalent(unitary(a), unitary(b))


if __name__ == "__main__":
    print("B side of toffoli_decomposition:")
    print(build_circuit().draw())
    print(f"{'pair':<24} {'expected':>8} {'ours':>5} {'Operator.equiv':>14} {'exact entries':>13} {'phase':>7}")
    for name, (a, b, eq, kind) in common.PAIRS.items():
        u, v = unitary(a), unitary(b)
        print(f"{name:<24} {str(eq):>8} {str(check(name)):>5} {str(library_equiv(a, b)):>14} "
              f"{str(bool(np.allclose(u, v))):>13} {global_phase(u, v) if eq else float('nan'):7.3f}")

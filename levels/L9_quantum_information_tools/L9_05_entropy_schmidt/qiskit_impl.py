"""L9-05 Entropy and Schmidt decomposition (Qiskit).

Statevector of each state, reduced density matrices with partial_trace, entropy from the eigenvalues (in bits),
compared with qiskit.quantum_info.entropy (base 2 by default) and with the Schmidt coefficients.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Statevector, entropy as qiskit_entropy, partial_trace

_spec = importlib.util.spec_from_file_location("l9_05_common", Path(__file__).parent / "common.py")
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
    return max(0.0, float(-np.sum(w * np.log2(w))))


def library_entropy(rho: np.ndarray) -> float:
    return float(qiskit_entropy(DensityMatrix(rho)))


def entanglement_entropy(name, keep=0) -> float:
    return entropy(reduced(name, keep))


if __name__ == "__main__":
    print(build_circuit().draw())
    print(f"{'state':<9} {'Schmidt coefficients':<22} {'rank':>4} {'S(A) bits':>10} {'S(B) bits':>10} {'Shannon of lambda^2':>20}")
    for name in common.STATES:
        lam, rank = common.schmidt(state(name))
        print(f"{name:<9} {str(np.round(lam, 4)):<22} {rank:>4} {entanglement_entropy(name, 0):10.4f} "
              f"{entanglement_entropy(name, 1):10.4f} {common.shannon_bits(lam ** 2):20.4f}")

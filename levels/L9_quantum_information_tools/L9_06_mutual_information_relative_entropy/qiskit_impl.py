"""L9-06 Mutual information and relative entropy (Qiskit).

DensityMatrix simulation (Kraus noise), reduced states with partial_trace, I(A:B) from the three entropies,
checked against qiskit.quantum_info.mutual_information (base 2).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, mutual_information as qiskit_mi, partial_trace

_spec = importlib.util.spec_from_file_location("l9_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
NOISE = {"depol": lambda p: [np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)],
         "phase_flip": lambda p: [np.sqrt(1 - p) * I2, np.sqrt(p) * Z]}


def build_circuit(name="noisy_bell") -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in common.STATES[name]:
        if op[0] not in NOISE:
            getattr(qc, op[0])(*op[1:])
    return qc


def _dm(name) -> DensityMatrix:
    rho = DensityMatrix.from_label("00")
    for op in common.STATES[name]:
        if op[0] in NOISE:
            rho = rho.evolve(Kraus(NOISE[op[0]](op[1])), [op[2]])
        else:
            qc = QuantumCircuit(2)
            getattr(qc, op[0])(*op[1:])
            rho = rho.evolve(qc)
    return rho


def density_matrix(name) -> np.ndarray:
    return _dm(name).reverse_qargs().data                          # q0-first


def reduced(name, keep: int) -> np.ndarray:
    return partial_trace(_dm(name), [1 - keep]).data


def mutual_information(name) -> float:
    return common.entropy(reduced(name, 0)) + common.entropy(reduced(name, 1)) - common.entropy(density_matrix(name))


def library_mi(name) -> float:
    return float(qiskit_mi(_dm(name)))


def mi_as_relative_entropy(name) -> float:
    return common.relative_entropy(density_matrix(name), np.kron(reduced(name, 0), reduced(name, 1)))


if __name__ == "__main__":
    print(f"{'state':<14} {'S(A)':>6} {'S(B)':>6} {'S(AB)':>6} {'I(A:B)':>7} {'S(rho||rhoA rhoB)':>18} {'classical MI':>13}")
    for name in common.STATES:
        sa, sb, sab = (common.entropy(m) for m in (reduced(name, 0), reduced(name, 1), density_matrix(name)))
        vals = [round(v, 3) + 0.0 for v in (sa, sb, sab, mutual_information(name), mi_as_relative_entropy(name),
                                            common.classical_mi(density_matrix(name)))]   # + 0.0 avoids "-0.000"
        print(f"{name:<14} {vals[0]:6.3f} {vals[1]:6.3f} {vals[2]:6.3f} {vals[3]:7.3f} {vals[4]:18.3f} {vals[5]:13.3f}")
    rho = density_matrix("noisy_bell")
    print(f"S(noisy_bell || I/4) = {common.relative_entropy(rho, np.eye(4) / 4):.4f} = 2 - S(AB) "
          f"= {2 - common.entropy(rho):.4f}")

"""L3-09 Data encoding: basis, angle, amplitude (Qiskit).

| Encoding  | Data            | Qubits for n values | Circuit                         |
|-----------|-----------------|---------------------|---------------------------------|
| basis     | bitstring       | n bits -> n qubits  | X where bit = 1                 |
| angle     | n real numbers  | n                   | RY(pi * x / x_max) on each      |
| amplitude | n real numbers  | log2(n)             | state with amplitudes x / |x|   |
All states returned qubit-0-first. Qiskit is little-endian, so the amplitude vector is
placed on the qubits in REVERSE order (as in L3-06).
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import StatePreparation
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l3_09_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def basis_circuit(bits: str) -> QuantumCircuit:
    qc = QuantumCircuit(len(bits))
    for i, b in enumerate(bits):
        if b == "1":
            qc.x(i)
    return qc


def angle_circuit(x, x_max: float = 1.0) -> QuantumCircuit:
    a = common.angles(x, x_max)
    qc = QuantumCircuit(len(a))
    for i in range(len(a)):
        qc.ry(a[i], i)
    return qc


def amplitude_circuit(x) -> QuantumCircuit:
    v = common.amplitude_ref(x)                       # pad to a power of 2 and normalise
    n = int(np.log2(len(v)))
    qc = QuantumCircuit(n)
    qc.append(StatePreparation(v), list(reversed(range(n))))   # reversed: Qiskit is little-endian
    return qc


def _sv(qc):
    return Statevector.from_instruction(qc).reverse_qargs().data


def basis_state(bits):
    return _sv(basis_circuit(bits))


def angle_state(x, x_max=1.0):
    return _sv(angle_circuit(x, x_max))


def amplitude_state(x):
    return _sv(amplitude_circuit(x))


def build_circuit() -> QuantumCircuit:
    return angle_circuit([0.2, 0.5, 0.9])


if __name__ == "__main__":
    data = [0.2, 0.5, 0.9]
    print(build_circuit().draw())
    print("basis '101'        :", np.round(basis_state("101").real, 3))
    print("angle", data, ":", np.round(angle_state(data).real, 3))
    print("   P(q_i = 1)      :", [round(float(np.sin(a / 2) ** 2), 3) for a in common.angles(data, 1.0)])
    print("amplitude [1,2,3,4]:", np.round(amplitude_state([1, 2, 3, 4]).real, 3))
    print("amplitude 5 values :", np.round(amplitude_state([1, 2, 3, 4, 5]).real, 3), "(padded to 8)")
    print("qubits for 8 values: angle", angle_circuit(np.ones(8)).num_qubits,
          "| amplitude", amplitude_circuit(np.ones(8)).num_qubits)

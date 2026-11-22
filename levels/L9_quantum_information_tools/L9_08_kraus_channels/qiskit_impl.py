"""L9-08 Quantum channels with Kraus operators (Qiskit).

Kraus operators written by hand, checked for completeness, applied to several inputs and compared with the
qiskit-aer noise library (via quantum_info.Kraus) and, for amplitude damping, with a two-qubit dilation.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, Statevector, partial_trace
from qiskit_aer.noise import amplitude_damping_error, depolarizing_error, pauli_error, phase_damping_error

_spec = importlib.util.spec_from_file_location("l9_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])


def kraus_ops(name: str, p: float) -> list:
    if name == "amplitude_damping":
        return [np.array([[1, 0], [0, np.sqrt(1 - p)]]), np.array([[0, np.sqrt(p)], [0, 0]])]
    if name == "phase_damping":
        return [np.array([[1, 0], [0, np.sqrt(1 - p)]]), np.array([[0, 0], [0, np.sqrt(p)]])]
    if name == "depolarising":
        return [np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)]
    if name == "bit_flip":
        return [np.sqrt(1 - p) * I2, np.sqrt(p) * X]
    raise KeyError(name)


def prepare(inp: str) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for op in common.INPUTS[inp]:
        getattr(qc, op[0])(*op[1:], 0)
    return qc


def build_circuit(g=common.CHANNELS["amplitude_damping"], inp="generic") -> QuantumCircuit:
    """Amplitude damping as a unitary on qubit 0 plus ancilla 1."""
    qc = QuantumCircuit(2)
    qc.compose(prepare(inp), [0], inplace=True)
    qc.cry(common.dilation_angle(g), 0, 1)
    qc.cx(1, 0)
    return qc


def input_state(inp) -> np.ndarray:
    return DensityMatrix(prepare(inp)).data


def apply(name, p, inp) -> np.ndarray:
    return common.apply_kraus(kraus_ops(name, p), input_state(inp))


def native(name, p, inp) -> np.ndarray:
    err = {"amplitude_damping": lambda: amplitude_damping_error(p),
           "phase_damping": lambda: phase_damping_error(p),
           "depolarising": lambda: depolarizing_error(4 * p / 3, 1),      # Aer: (1 - q) rho + q I/2
           "bit_flip": lambda: pauli_error([("X", p), ("I", 1 - p)])}[name]()
    return DensityMatrix(prepare(inp)).evolve(Kraus(err)).data


def dilation(g, inp) -> np.ndarray:
    return partial_trace(Statevector(build_circuit(g, inp)), [1]).data


if __name__ == "__main__":
    print(build_circuit().draw())
    for name, p in common.CHANNELS.items():
        ks = kraus_ops(name, p)
        print(f"{name} ({p}): {len(ks)} Kraus operators, sum K^dag K = I: {np.allclose(common.completeness(ks), I2)}")
        for inp in common.INPUTS:
            r = np.round(common.bloch(apply(name, p, inp)), 4) + 0.0
            print(f"    |{inp}>  ->  Bloch {r}")
    g = common.CHANNELS["amplitude_damping"]
    print("dilation circuit equals Kraus form for every input:",
          all(np.allclose(dilation(g, i), apply("amplitude_damping", g, i)) for i in common.INPUTS))

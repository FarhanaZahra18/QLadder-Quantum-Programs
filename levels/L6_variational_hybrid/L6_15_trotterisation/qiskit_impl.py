"""L6-15 Time evolution with Trotterisation (Qiskit).

Simulate exp(-iHT)|000> for the 3-qubit transverse-field Ising chain by repeating n Trotter steps:
RZZ(-2 J dt) on each bond, then RX(-2 h dt) on each qubit, with dt = T / n. Compare with the exact state.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_15_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N


def trotter_circuit(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> QuantumCircuit:
    dt = t / n
    qc = QuantumCircuit(N)
    for _ in range(n):
        for q in range(N - 1):
            qc.rzz(-2 * j * dt, q, q + 1)
        for q in range(N):
            qc.rx(-2 * h * dt, q)
    return qc


def build_circuit():
    return trotter_circuit(2)


def state(n: int, t=common.T, j=common.J, h=common.H_FIELD) -> np.ndarray:
    return Statevector.from_instruction(trotter_circuit(n, t, j, h)).reverse_qargs().data


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    exact = common.exact_state()
    print(f"T = {common.T}, J = {common.J}, h = {common.H_FIELD} | exact <Z0>(T) = {common.z0(exact):+.5f}")
    print("steps n | infidelity 1 - F | (1 - F) x n^2 | <Z0>     | error in <Z0>")
    for n in common.STEPS:
        s = state(n)
        err = 1 - common.fidelity(s, exact)
        print(f"{n:7} | {err:.2e}          | {err * n * n:.3f}         | {common.z0(s):+.5f} | "
              f"{abs(common.z0(s) - common.z0(exact)):.2e}")

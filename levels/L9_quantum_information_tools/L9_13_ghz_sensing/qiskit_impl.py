"""L9-13 GHZ sensing: standard vs Heisenberg limit (Qiskit).

Statevector simulations of the product and GHZ probes; quantum Fisher information from the state's phase
derivative, classical Fisher information of the actual readout, for N = 1 ... 4.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l9_13_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def encode(qc: QuantumCircuit, n: int, phi: float):
    for q in range(n):
        qc.rz(phi, q)


def ghz_probe(n, phi) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    qc.h(0)
    for q in range(n - 1):
        qc.cx(q, q + 1)
    encode(qc, n, phi)
    return qc


def product_probe(n, phi) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    qc.h(range(n))
    encode(qc, n, phi)
    return qc


def build_circuit(n=4, phi=common.PHI) -> QuantumCircuit:
    qc = ghz_probe(n, phi)
    for q in reversed(range(n - 1)):
        qc.cx(q, q + 1)
    qc.h(0)
    qc.measure_all()
    return qc


def state(kind, n, phi) -> np.ndarray:
    qc = ghz_probe(n, phi) if kind == "ghz" else product_probe(n, phi)
    return Statevector(qc.reverse_bits()).data


def readout_probs(kind, n, phi) -> np.ndarray:
    """GHZ: P(q0 = 0, 1) after decoding. Product: all 2^n outcomes after H on every qubit."""
    if kind == "ghz":
        qc = ghz_probe(n, phi)
        for q in reversed(range(n - 1)):
            qc.cx(q, q + 1)
        qc.h(0)
        return Statevector(qc).probabilities([0])
    qc = product_probe(n, phi)
    qc.h(range(n))
    return Statevector(qc.reverse_bits()).probabilities()


def fisher(kind, n, phi=common.PHI):
    return (common.qfi(lambda p: state(kind, n, p), phi), common.cfi(lambda p: readout_probs(kind, n, p), phi))


if __name__ == "__main__":
    print(build_circuit().draw())
    print(f"{'N':>2} {'F_Q product':>12} {'F_Q GHZ':>8} {'F_C GHZ readout':>16} {'dphi product':>13} {'dphi GHZ':>9}")
    for n in common.N_VALUES:
        fp, _ = fisher("product", n)
        fg, cg = fisher("ghz", n)
        print(f"{n:>2} {fp:12.4f} {fg:8.4f} {cg:16.4f} {1 / np.sqrt(fp):13.4f} {1 / np.sqrt(fg):9.4f}")
    print("GHZ fringe P(q0 = 0), N = 4:", np.round([readout_probs("ghz", 4, p)[0] for p in common.PHIS], 3))

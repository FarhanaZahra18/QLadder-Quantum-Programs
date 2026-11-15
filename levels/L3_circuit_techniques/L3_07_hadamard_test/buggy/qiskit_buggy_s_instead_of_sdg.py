"""L3-07 BUGGY (qiskit): s_instead_of_sdg.

The imaginary-part circuit uses S instead of S-dagger, so Im<psi|U|psi> comes out
with the WRONG SIGN. Real part is untouched; Hermitian U (Z, X, Y: Im = 0) hides it.
"""
import importlib.util
from pathlib import Path

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.circuit.library import UnitaryGate
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l3_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(U=common.T, psi=common.PSI, imag: bool = False, measure: bool = False) -> QuantumCircuit:
    qc = QuantumCircuit(QuantumRegister(2, "q"), ClassicalRegister(1, "c"))
    qc.ry(psi[0], 1)
    qc.p(psi[1], 1)
    qc.barrier()
    qc.h(0)
    if imag:
        qc.s(0)  # BUG: S instead of S-dagger; flips the sign of the imaginary part
    qc.append(UnitaryGate(U, label="U").control(1), [0, 1])   # control q0, target q1
    qc.h(0)
    if measure:
        qc.measure(0, 0)
    return qc


def _p0(U, psi, imag):
    return float(Statevector.from_instruction(build_circuit(U, psi, imag)).probabilities([0])[0])


def expectation(U, psi=common.PSI) -> complex:
    """Exact <psi|U|psi> from the two circuits' P(0)."""
    return complex(2 * _p0(U, psi, False) - 1, 2 * _p0(U, psi, True) - 1)


def estimate(U, psi=common.PSI, shots: int = 4000, seed: int = 42) -> complex:
    sampler = StatevectorSampler(seed=seed)
    parts = []
    for imag in (False, True):
        counts = sampler.run([build_circuit(U, psi, imag, measure=True)], shots=shots).result()[0].data.c.get_counts()
        parts.append(2 * counts.get("0", 0) / shots - 1)
    return complex(*parts)

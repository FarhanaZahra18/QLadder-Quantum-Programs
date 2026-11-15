"""L3-07 Hadamard test (Qiskit).

q0 = ancilla, q1 = system in |psi>.
    H(q0) -> [S-dagger(q0) for the imaginary part] -> controlled-U(q0 -> q1) -> H(q0) -> measure q0
Real part:      P(0) = (1 + Re<psi|U|psi>) / 2
Imaginary part: P(0) = (1 + Im<psi|U|psi>) / 2   (with S-dagger)
Controlled-U kicks U's phase back onto the ancilla (L3-01); the last H turns it into a probability.
Used in phase estimation (L5) and to measure expectation values in VQE-style algorithms.
"""
import importlib.util
from pathlib import Path

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit.circuit.library import UnitaryGate
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l3_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(U=common.T, psi=common.PSI, imag: bool = False, measure: bool = False) -> QuantumCircuit:
    qc = QuantumCircuit(QuantumRegister(2, "q"), ClassicalRegister(1, "c"))
    qc.ry(psi[0], 1)
    qc.p(psi[1], 1)
    qc.barrier()
    qc.h(0)
    if imag:
        qc.sdg(0)                     # S-dagger selects the imaginary part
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


if __name__ == "__main__":
    print(build_circuit(imag=True).draw())
    print("U        | expected <psi|U|psi> | Hadamard test (exact) | estimate (4000 shots)")
    for name, U in common.UNITARIES.items():
        e, h, s = common.expected(U), expectation(U), estimate(U)
        print(f"{name:8} | {e.real:+.3f} {e.imag:+.3f}i       | {h.real:+.3f} {h.imag:+.3f}i        | {s.real:+.3f} {s.imag:+.3f}i")

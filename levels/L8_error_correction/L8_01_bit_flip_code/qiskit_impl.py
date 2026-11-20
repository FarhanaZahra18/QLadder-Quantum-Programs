"""L8-01 Bit-flip code (Qiskit).

Encode one qubit into three, flip some data qubits, read the syndrome into two ancillas, correct with
controlled X gates (the classical "if syndrome = s then fix qubit t" done coherently), decode and check
that the original state comes back. Statevector, qubit-0-first.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l8_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
TABLE = {"00": None, "10": 0, "11": 1, "01": 2}                  # syndrome (q3, q4) -> data qubit to fix


def encode(qc, theta):
    qc.ry(theta, 0)
    qc.cx(0, 1)
    qc.cx(0, 2)


def measure_syndrome(qc):
    qc.cx(0, 3)
    qc.cx(1, 3)
    qc.cx(1, 4)
    qc.cx(2, 4)


def correct(qc):
    for s, target in TABLE.items():
        if target is not None:
            # control qubits [3, 4]; Qiskit's ctrl_state is little-endian, so the string is reversed
            qc.append(XGate().control(2, ctrl_state=s[::-1]), [3, 4, target])


def decode(qc, theta):
    qc.cx(0, 2)
    qc.cx(0, 1)
    qc.ry(-theta, 0)


def build_circuit(theta=1.2, flipped=(1,)) -> QuantumCircuit:
    qc = QuantumCircuit(5)
    encode(qc, theta)
    qc.barrier()
    for q in flipped:
        qc.x(q)
    qc.barrier()
    measure_syndrome(qc)
    correct(qc)
    decode(qc, theta)
    return qc


def syndrome(theta, flipped) -> str:
    qc = QuantumCircuit(5)
    encode(qc, theta)
    for q in flipped:
        qc.x(q)
    measure_syndrome(qc)
    p = Statevector(qc).reverse_qargs().probabilities_dict(qargs=None)
    best = max(p, key=p.get)
    return best[3:5]


def success(theta, flipped) -> float:
    """P(q0 = 0) after correction and decoding."""
    sv = Statevector(build_circuit(theta, flipped))
    return float(sv.probabilities([0])[0])


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    print("error on | syndrome (q3 q4) | P(original state recovered), theta = 0, pi, 1.2")
    for err in (None, 0, 1, 2):
        f = [] if err is None else [err]
        print(f"  {str(err):5}  | {syndrome(1.2, f)}               | "
              + ", ".join(f"{success(t, f):.3f}" for t in common.THETAS))
    print("two flips (q0, q1), logical |0>:", round(success(0.0, [0, 1]), 3), " <- the code fails: it 'corrects' q2 instead")
    for p in (0.01, 0.05, 0.1, 0.3):
        print(f"bit-flip probability p = {p}: logical error {common.logical_error(success, p):.5f} "
              f"(3p^2 - 2p^3 = {common.logical_error_model(p):.5f}), unprotected {p}")

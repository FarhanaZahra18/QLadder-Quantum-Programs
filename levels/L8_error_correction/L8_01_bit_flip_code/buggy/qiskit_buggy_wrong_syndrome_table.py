"""L8-01 BUGGY (qiskit): wrong_syndrome_table.

The correction table sends syndrome 10 to q2 and 01 to q0 (swapped). No error and an error on the
middle qubit q1 are still handled correctly; an error on q0 or q2 becomes two errors and the code fails.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.circuit.library import XGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l8_01_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
TABLE = {"00": None, "10": 2, "11": 1, "01": 0}                  # BUG: q0 and q2 swapped in the syndrome table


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


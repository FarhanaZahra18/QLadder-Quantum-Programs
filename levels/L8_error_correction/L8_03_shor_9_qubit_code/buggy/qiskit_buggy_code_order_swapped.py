"""L8-03 BUGGY (qiskit): code_order_swapped.

The inner and outer codes are applied in the wrong order (and undone in the matching wrong order). With
no error everything is undone exactly, and logical |0> survives every single error, but superpositions
are not protected against X errors on q0, q3, q6 or Z errors on q1, q2.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l8_03_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


ORDER = ("inner", "outer")                                       # BUG: inner and outer code swapped


def outer_encode(qc):
    qc.cx(0, 3)
    qc.cx(0, 6)
    qc.h(common.BLOCKS)


def inner_encode(qc):
    for b in common.BLOCKS:
        qc.cx(b, b + 1)
        qc.cx(b, b + 2)


def inner_decode(qc):
    for b in common.BLOCKS:                                       # majority vote inside each block fixes an X
        qc.cx(b, b + 1)
        qc.cx(b, b + 2)
        qc.ccx(b + 1, b + 2, b)


def outer_decode(qc):
    qc.h(common.BLOCKS)                                           # majority vote over the blocks fixes a Z
    qc.cx(0, 3)
    qc.cx(0, 6)
    qc.ccx(3, 6, 0)


ENCODERS = {"outer": outer_encode, "inner": inner_encode}
DECODERS = {"outer": outer_decode, "inner": inner_decode}


def encode(qc):
    for name in ORDER:
        ENCODERS[name](qc)


def decode(qc):
    for name in reversed(ORDER):                                  # undo in the opposite order
        DECODERS[name](qc)


def apply_error(qc, kind, qubit):
    if kind == "u":
        qc.append(UnitaryGate(common.u3(*common.RANDOM_U)), [qubit])
    elif kind is not None:
        getattr(qc, kind)(qubit)


def build_circuit(theta=1.2, kind="y", qubit=4) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    qc.ry(theta, 0)
    encode(qc)
    qc.barrier()
    apply_error(qc, kind, qubit)
    qc.barrier()
    decode(qc)
    qc.ry(-theta, 0)
    return qc


def two_errors(theta, first, second) -> float:
    qc = QuantumCircuit(common.N)
    qc.ry(theta, 0)
    encode(qc)
    apply_error(qc, *first)
    apply_error(qc, *second)
    decode(qc)
    qc.ry(-theta, 0)
    return float(Statevector(qc).probabilities([0])[0])


def success(theta, kind=None, qubit=0) -> float:
    return float(Statevector(build_circuit(theta, kind, qubit)).probabilities([0])[0])


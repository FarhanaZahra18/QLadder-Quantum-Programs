"""L8-04 BUGGY (qiskit): wrong_stabiliser.

The third stabiliser is measured on qubits 0, 2, 4, 5 instead of 0, 2, 4, 6. That operator is not a
stabiliser of the code, so its value on a code state is not +1, and errors on some qubits are decoded wrongly.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l8_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
SUPPORTS = ((3, 4, 5, 6), (1, 2, 5, 6), (0, 2, 4, 5))            # BUG: last stabiliser has qubit 5, not 6


def pauli(kind: str, support) -> SparsePauliOp:
    label = ["I"] * common.N
    for q in support:
        label[q] = kind
    return SparsePauliOp("".join(reversed(label)))                # Qiskit labels are q6 ... q0


def encode(qc, theta):
    qc.ry(theta, 2)
    qc.cx(2, 4)
    qc.cx(2, 5)
    for pivot, support in common.PIVOTS.items():
        qc.h(pivot)
        for q in support:
            if q != pivot:
                qc.cx(pivot, q)


def build_circuit(theta=1.2, kind="y", qubit=5) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    encode(qc, theta)
    if kind:
        getattr(qc, kind)(qubit)
    return qc


def syndrome(state: Statevector):
    """(bits from Z-type stabilisers -> X errors, bits from X-type stabilisers -> Z errors)."""
    z_bits = [state.expectation_value(pauli("Z", s)).real < -0.5 for s in SUPPORTS]
    x_bits = [state.expectation_value(pauli("X", s)).real < -0.5 for s in SUPPORTS]
    return z_bits, x_bits


def correct_and_decode(theta, kind=None, qubit=0) -> float:
    qc = build_circuit(theta, kind, qubit)
    z_bits, x_bits = syndrome(Statevector(qc))
    fix_x, fix_z = common.decode_syndrome(z_bits), common.decode_syndrome(x_bits)
    if fix_x is not None:
        qc.x(fix_x)
    if fix_z is not None:
        qc.z(fix_z)
    enc = QuantumCircuit(common.N)
    encode(enc, theta)
    qc.compose(enc.inverse(), inplace=True)                       # undo the encoding
    return float(Statevector(qc).probabilities([2])[0])          # q2 holds the logical qubit; RY(-theta) included


def success(theta, kind=None, qubit=0) -> float:
    return correct_and_decode(theta, kind, qubit)


def stabilisers_commute() -> bool:
    ops = [pauli(k, s) for k in "XZ" for s in SUPPORTS]
    return all((a @ b - b @ a).simplify().size == 1 and abs((a @ b - b @ a).simplify().coeffs[0]) < 1e-12
               for a in ops for b in ops)


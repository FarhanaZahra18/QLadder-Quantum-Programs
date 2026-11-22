"""L8-06 BUGGY (qiskit): wrong_stabiliser_layout.

The bottom X-type boundary stabiliser is measured on qubits 7, 8 instead of 6, 7. X7X8 overlaps Z3Z4Z6Z7 and Z5Z8 on one
qubit each, so it is not a stabiliser: its value on a code state is 0, and a Z error on q6 is no longer seen.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l8_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
STABILISERS = (("Z", (1, 2, 4, 5)), ("Z", (3, 4, 6, 7)), ("Z", (0, 3)), ("Z", (5, 8)),
               ("X", (0, 1, 3, 4)), ("X", (4, 5, 7, 8)), ("X", (1, 2)), ("X", (7, 8)))   # BUG: bottom boundary should be 6, 7


def encode(qc: QuantumCircuit, state: str):
    """|0_L>: H on each X pivot, CNOT to the rest of its support. |+_L>: the same on the Z supports, then H on all."""
    supports, pivots = (common.X_SUPPORTS, common.X_PIVOTS) if state == "0" else (common.Z_SUPPORTS, common.Z_PIVOTS)
    for p, s in zip(pivots, supports):
        qc.h(p)
        for q in s:
            if q != p:
                qc.cx(p, q)
    if state == "+":
        qc.h(range(common.N_DATA))


def extract_syndrome(qc: QuantumCircuit):
    for i, (kind, support) in enumerate(STABILISERS):
        a = common.N_DATA + i
        if kind == "Z":
            for q in support:
                qc.cx(q, a)
        else:
            qc.h(a)
            for q in support:
                qc.cx(a, q)
            qc.h(a)


def build_circuit(state="0", kind=None, qubit=0) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    encode(qc, state)
    if kind:
        getattr(qc, kind)(qubit)
    extract_syndrome(qc)
    return qc


def _run(state, kind, qubit):
    sv = Statevector(build_circuit(state, kind, qubit))                # bit = 1 when <S> < -0.5
    bits = [bool(sv.probabilities([common.N_DATA + i])[1] > 0.75) for i in range(len(STABILISERS))]
    return sv, bits


def stabiliser_values(state="0"):
    """<S> = 1 - 2 P(ancilla = 1) on the error-free code state."""
    sv, _ = _run(state, None, 0)
    return [1 - 2 * float(sv.probabilities([common.N_DATA + i])[1]) for i in range(len(STABILISERS))]


def syndrome(state="0", kind=None, qubit=0):
    return _run(state, kind, qubit)[1]


def _pauli(kind, qubits):
    label = ["I"] * common.N
    for q in qubits:
        label[q] = kind
    return SparsePauliOp("".join(reversed(label)))                # Qiskit labels run q16 ... q0


def logical_value(state="0", kind=None, qubit=0) -> float:
    """+1 when the logical state survives error + correction, -1 for a logical error."""
    _, bits = _run(state, kind, qubit)
    fx, fz = common.decode(bits)
    qc = build_circuit(state, kind, qubit)
    if fx is not None:
        qc.x(fx)
    if fz is not None:
        qc.z(fz)
    obs = _pauli("Z", common.LOGICAL_Z) if state == "0" else _pauli("X", common.LOGICAL_X)
    return float(Statevector(qc).expectation_value(obs).real)

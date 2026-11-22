"""L8-03 Shor's 9-qubit code (Qiskit).

Encode one qubit into nine (phase-flip code of bit-flip codes), apply any single-qubit error, and decode
with majority-vote Toffolis, which corrects the error without measuring. Statevector, q0-first.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l8_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


ORDER = ("outer", "inner")                                       # encode outer (phase) code first, then inner (bit)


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


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    print("no error:", [round(success(t), 3) for t in common.THETAS])
    for kind in common.ERRORS + ("u",):
        worst = min(success(t, kind, q) for t in common.THETAS for q in range(common.N))
        print(f"error {kind} on any of the 9 qubits, any of 4 states: worst recovery {worst:.6f}")
    print("two X errors in one block (q0, q1), logical |+>:", round(two_errors(common.math.pi / 2, ("x", 0), ("x", 1)), 3),
          "<- fails: acts as a logical Z")
    print("two Z errors in two blocks (q0, q3), logical |0>:", round(two_errors(0.0, ("z", 0), ("z", 3)), 3),
          "<- fails: acts as a logical X")
    print("X on q0 plus Z on q4 (different kinds), theta = 1.2:", round(two_errors(1.2, ("x", 0), ("z", 4)), 3), "<- corrected")

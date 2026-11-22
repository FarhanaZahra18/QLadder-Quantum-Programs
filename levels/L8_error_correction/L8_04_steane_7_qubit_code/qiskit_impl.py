"""L8-04 Steane 7-qubit code (Qiskit).

Encode, apply one Pauli error, read the six stabilisers as expectation values (SparsePauliOp), decode the
syndrome to a qubit, correct, decode the code and check that the logical state came back. Statevector, q0-first.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l8_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
SUPPORTS = ((3, 4, 5, 6), (1, 2, 5, 6), (0, 2, 4, 6))            # stabiliser supports, in WEIGHTS order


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


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    st = Statevector(build_circuit(1.2, None))
    print("code state: all six stabilisers = +1:",
          all(abs(st.expectation_value(pauli(k, s)).real - 1) < 1e-9 for k in "XZ" for s in SUPPORTS))
    print("error | qubit | syndrome (Z-type bits, X-type bits) -> fix | recovered (theta = 0, pi/2, 1.2, pi)")
    for kind in common.ERRORS:
        for q in range(common.N):
            zb, xb = syndrome(Statevector(build_circuit(1.2, kind, q)))
            rec = [success(t, kind, q) for t in common.THETAS]
            print(f"  {kind}   |   {q}   | {''.join(str(int(b)) for b in zb)} {''.join(str(int(b)) for b in xb)} "
                  f"-> X{common.decode_syndrome(zb)} Z{common.decode_syndrome(xb)} | {min(rec):.3f}")

"""L8-04 Steane 7-qubit code (PennyLane). Same encoder, stabilisers and syndrome decoding as qiskit_impl.py;
stabilisers measured as qml.expval of Pauli products."""
import importlib.util
from functools import reduce
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l8_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=common.N)
SUPPORTS = ((3, 4, 5, 6), (1, 2, 5, 6), (0, 2, 4, 6))            # stabiliser supports, in WEIGHTS order
PAULI = {"X": qml.PauliX, "Y": qml.PauliY, "Z": qml.PauliZ}


def encode(theta):
    qml.RY(theta, wires=2)
    qml.CNOT(wires=[2, 4])
    qml.CNOT(wires=[2, 5])
    for pivot, support in common.PIVOTS.items():
        qml.Hadamard(wires=pivot)
        for q in support:
            if q != pivot:
                qml.CNOT(wires=[pivot, q])


def _error(kind, qubit):
    if kind:
        PAULI[kind.upper()](wires=qubit)


@qml.qnode(dev)
def _stabilisers(theta, kind, qubit):
    encode(theta)
    _error(kind, qubit)
    return [qml.expval(reduce(lambda a, b: a @ b, [PAULI[k](q) for q in s])) for k in "ZX" for s in SUPPORTS]


@qml.qnode(dev)
def _after_correction(theta, kind, qubit, fix_x, fix_z):
    encode(theta)
    _error(kind, qubit)
    if fix_x is not None:
        qml.PauliX(wires=fix_x)
    if fix_z is not None:
        qml.PauliZ(wires=fix_z)
    qml.adjoint(encode)(theta)                                    # undo the encoding (includes RY(-theta))
    return qml.probs(wires=2)


def syndrome(theta, kind=None, qubit=0):
    vals = [float(v) for v in _stabilisers(theta, kind, qubit)]
    return [v < -0.5 for v in vals[:3]], [v < -0.5 for v in vals[3:]]


def success(theta, kind=None, qubit=0) -> float:
    z_bits, x_bits = syndrome(theta, kind, qubit)
    return float(_after_correction(theta, kind, qubit, common.decode_syndrome(z_bits), common.decode_syndrome(x_bits))[0])


if __name__ == "__main__":
    for kind in common.ERRORS:
        worst = min(success(t, kind, q) for t in common.THETAS for q in range(common.N))
        print(f"{kind} error on any of the 7 qubits, any state: worst recovery {worst:.6f}")

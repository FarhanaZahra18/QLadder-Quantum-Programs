"""L8-03 Shor's 9-qubit code (Cirq). Same encoders, decoders (Toffoli majority votes) and order as
qiskit_impl.py."""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)
SIM = cirq.Simulator(dtype=np.complex128)
ORDER = ("outer", "inner")                                       # encode outer (phase) code first, then inner (bit)


def outer_encode() -> list:
    return [cirq.CNOT(Q[0], Q[3]), cirq.CNOT(Q[0], Q[6])] + [cirq.H(Q[b]) for b in common.BLOCKS]


def inner_encode() -> list:
    return [g for b in common.BLOCKS for g in (cirq.CNOT(Q[b], Q[b + 1]), cirq.CNOT(Q[b], Q[b + 2]))]


def inner_decode() -> list:                                       # majority vote inside each block fixes an X
    return [g for b in common.BLOCKS
            for g in (cirq.CNOT(Q[b], Q[b + 1]), cirq.CNOT(Q[b], Q[b + 2]), cirq.TOFFOLI(Q[b + 1], Q[b + 2], Q[b]))]


def outer_decode() -> list:                                       # majority vote over the blocks fixes a Z
    return [cirq.H(Q[b]) for b in common.BLOCKS] + [cirq.CNOT(Q[0], Q[3]), cirq.CNOT(Q[0], Q[6]),
                                                     cirq.TOFFOLI(Q[3], Q[6], Q[0])]


ENCODERS = {"outer": outer_encode, "inner": inner_encode}
DECODERS = {"outer": outer_decode, "inner": inner_decode}
PAULI = {"x": cirq.X, "y": cirq.Y, "z": cirq.Z}


def _error(kind, qubit) -> list:
    if kind == "u":
        return [cirq.MatrixGate(common.u3(*common.RANDOM_U)).on(Q[qubit])]
    return [] if kind is None else [PAULI[kind](Q[qubit])]


def circuit(theta, errors) -> cirq.Circuit:
    ops = [cirq.ry(theta).on(Q[0])]
    for name in ORDER:
        ops += ENCODERS[name]()
    for kind, qubit in errors:
        ops += _error(kind, qubit)
    for name in reversed(ORDER):                                  # undo in the opposite order
        ops += DECODERS[name]()
    ops += [cirq.ry(-theta).on(Q[0])] + [cirq.I(q) for q in Q]
    return cirq.Circuit(ops)


def _p0(c) -> float:
    psi = SIM.simulate(c, qubit_order=Q).final_state_vector
    return float((np.abs(psi) ** 2).reshape([2] * common.N)[0].sum())


def success(theta, kind=None, qubit=0) -> float:
    return _p0(circuit(theta, [(kind, qubit)]))


def two_errors(theta, first, second) -> float:
    return _p0(circuit(theta, [first, second]))


if __name__ == "__main__":
    for kind in common.ERRORS + ("u",):
        worst = min(success(t, kind, q) for t in common.THETAS for q in range(common.N))
        print(f"error {kind} on any qubit, any state: worst recovery {worst:.6f}")

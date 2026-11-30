"""L10-03 Circuit equivalence checking (Cirq).

Unitaries from cirq.unitary (qubits in order q0, q1, q2), compared up to a global phase as in qiskit_impl.py
and cross-checked with cirq.allclose_up_to_global_phase.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l10_03_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)
ONE = {"h": cirq.H, "x": cirq.X, "y": cirq.Y, "z": cirq.Z, "t": cirq.T, "s": cirq.S, "tdg": cirq.T ** -1}


def equivalent(u: np.ndarray, v: np.ndarray, atol=1e-9) -> bool:
    """True if v = e^(i a) u for some a."""
    return bool(abs(abs(np.trace(u.conj().T @ v)) - u.shape[0]) < atol)


def global_phase(u, v) -> float:
    return float(np.angle(np.trace(u.conj().T @ v)))


def _op(op):
    k = op[0]
    if k in ONE:
        return ONE[k](Q[op[1]])
    if k == "rz":
        return cirq.rz(op[1]).on(Q[op[2]])
    if k == "rx":
        return cirq.rx(op[1]).on(Q[op[2]])
    if k == "p":
        return cirq.ZPowGate(exponent=op[1] / np.pi).on(Q[op[2]])
    if k == "cx":
        return cirq.CNOT(Q[op[1]], Q[op[2]])
    if k == "cz":
        return cirq.CZ(Q[op[1]], Q[op[2]])
    if k == "swap":
        return cirq.SWAP(Q[op[1]], Q[op[2]])
    if k == "ccx":
        return cirq.CCX(*(Q[i] for i in op[1:]))
    if k == "ccz":
        return cirq.CCZ(*(Q[i] for i in op[1:]))
    if k == "crz":
        return cirq.rz(op[1]).on(Q[op[3]]).controlled_by(Q[op[2]])
    if k == "cp":
        return cirq.CZPowGate(exponent=op[1] / np.pi).on(Q[op[2]], Q[op[3]])
    raise KeyError(k)


def build_circuit(ops=None) -> cirq.Circuit:
    return cirq.Circuit([_op(o) for o in (common.TOFFOLI if ops is None else ops)])


def unitary(ops) -> np.ndarray:
    c = cirq.Circuit(cirq.I.on_each(*Q)) + build_circuit(ops)      # identity on all 3 so the size is always 8 x 8
    return cirq.unitary(c)


def library_equiv(ops_a, ops_b) -> bool:
    return bool(cirq.allclose_up_to_global_phase(unitary(ops_a), unitary(ops_b)))


def check(name) -> bool:
    a, b, _, _ = common.PAIRS[name]
    return equivalent(unitary(a), unitary(b))


if __name__ == "__main__":
    for name, (a, b, eq, kind) in common.PAIRS.items():
        print(f"{name:<24} expected {eq!s:<5} ours {check(name)!s:<5} library {library_equiv(a, b)}")

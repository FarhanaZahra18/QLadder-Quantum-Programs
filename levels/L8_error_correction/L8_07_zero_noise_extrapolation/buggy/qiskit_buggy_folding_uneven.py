"""L8-07 BUGGY (qiskit): folding_uneven.

Only the CNOTs are folded; the one-qubit gates are not. The extrapolation still assumes that ALL noise
was multiplied by lambda. If one-qubit gates were noiseless this would be harmless, so a noise model with
two-qubit noise only cannot see the bug.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l8_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
ZZ = SparsePauliOp("ZZ")


def depol(p):
    return Kraus([np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)])


def fold(ops, scale: int) -> list:
    k = (scale - 1) // 2
    out = []
    for op in ops:
        out.append(op)
        out += [common.inverse(op), op] * (k if op[0] == "cx" else 0)        # BUG: only the CNOTs are folded
    return out


def to_circuit(ops) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    for op in ops:
        if op[0] == "ry":
            qc.ry(op[1], op[2])
        else:
            qc.cx(op[1], op[2])
    return qc


def build_circuit() -> QuantumCircuit:
    return to_circuit(common.OPS)


def ideal() -> float:
    return float(Statevector(to_circuit(common.OPS)).expectation_value(ZZ).real)


def noisy(ops, p1=common.P1, p2=common.P2) -> float:
    rho = DensityMatrix.from_label("00")
    for op in ops:
        if op[0] == "ry":
            rho = rho.evolve(to_circuit([op])).evolve(depol(p1), [op[2]])
        else:
            rho = rho.evolve(to_circuit([op]))
            rho = rho.evolve(depol(p2), [op[1]]).evolve(depol(p2), [op[2]])
    return float(rho.expectation_value(ZZ).real)


def zne(p1=common.P1, p2=common.P2) -> dict:
    values = [noisy(fold(common.OPS, s), p1, p2) for s in common.SCALES]
    return {"values": dict(zip(common.SCALES, values)), "richardson": common.richardson(common.SCALES, values),
            "linear": common.linear(common.SCALES, values)}


"""L8-07 Zero-noise extrapolation (Qiskit).

Fold every gate G -> G (G^dagger G)^k to multiply the noise by lambda = 2k + 1, measure <Z0 Z1> with a
DensityMatrix simulation (depolarising Kraus noise after each gate), and extrapolate back to lambda = 0.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import DensityMatrix, Kraus, SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l8_07_common", Path(__file__).parent / "common.py")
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
        out += [common.inverse(op), op] * k                                  # every gate folded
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


if __name__ == "__main__":
    print(build_circuit().draw())
    print("folded once (lambda = 3):", len(fold(common.OPS, 3)), "gates instead of", len(common.OPS))
    r = zne()
    print(f"ideal <Z0 Z1> = {ideal():.4f}")
    for s, v in r["values"].items():
        print(f"  lambda = {s}: {v:.4f}")
    print(f"ZNE linear: {r['linear']:.4f} | ZNE Richardson: {r['richardson']:.4f}")
    print(f"error: raw {abs(r['values'][1] - ideal()):.4f}, Richardson {abs(r['richardson'] - ideal()):.4f}")

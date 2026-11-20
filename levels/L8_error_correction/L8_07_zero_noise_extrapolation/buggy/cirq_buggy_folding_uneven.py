"""L8-07 BUGGY (cirq): folding_uneven.

Only the CNOTs are folded; the one-qubit gates are not. The extrapolation still assumes that ALL noise
was multiplied by lambda. If one-qubit gates were noiseless this would be harmless, so a noise model with
two-qubit noise only cannot see the bug.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_07_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)
ZZ = cirq.Z(Q[0]) * cirq.Z(Q[1])


def fold(ops, scale: int) -> list:
    k = (scale - 1) // 2
    out = []
    for op in ops:
        out.append(op)
        out += [common.inverse(op), op] * (k if op[0] == "cx" else 0)        # BUG: only the CNOTs are folded
    return out


def to_circuit(ops, p1=0.0, p2=0.0) -> cirq.Circuit:
    c = []
    for op in ops:
        if op[0] == "ry":
            c.append(cirq.ry(op[1]).on(Q[op[2]]))
            if p1:
                c.append(cirq.depolarize(p1).on(Q[op[2]]))
        else:
            c.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
            if p2:
                c += [cirq.depolarize(p2).on(Q[op[1]]), cirq.depolarize(p2).on(Q[op[2]])]
    return cirq.Circuit(c)


def _zz(circuit) -> float:
    rho = SIM.simulate(circuit, qubit_order=Q).final_density_matrix
    return float(np.real(np.trace(rho @ ZZ.matrix(Q))))


def ideal() -> float:
    return _zz(to_circuit(common.OPS))


def noisy(ops, p1=common.P1, p2=common.P2) -> float:
    return _zz(to_circuit(ops, p1, p2))


def zne(p1=common.P1, p2=common.P2) -> dict:
    values = [noisy(fold(common.OPS, s), p1, p2) for s in common.SCALES]
    return {"values": dict(zip(common.SCALES, values)), "richardson": common.richardson(common.SCALES, values),
            "linear": common.linear(common.SCALES, values)}


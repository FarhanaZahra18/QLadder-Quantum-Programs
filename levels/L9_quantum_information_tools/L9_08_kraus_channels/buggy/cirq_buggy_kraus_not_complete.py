"""L9-08 BUGGY (cirq): kraus_not_complete.

The amplitude-damping K0 has 1 - g where it needs sqrt(1 - g), so sum K^dagger K is not the identity and the
channel loses trace. For g = 0 and g = 1 the two agree, and |0> is never affected.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
I2, X, Y, Z = np.eye(2), np.array([[0, 1], [1, 0]]), np.array([[0, -1j], [1j, 0]]), np.diag([1, -1])
Q = cirq.LineQubit.range(2)
DM = cirq.DensityMatrixSimulator(dtype=np.complex128)
NATIVE = {"amplitude_damping": cirq.amplitude_damp, "phase_damping": cirq.phase_damp,
          "depolarising": cirq.depolarize, "bit_flip": cirq.bit_flip}
GATES = {"x": cirq.X, "h": cirq.H, "s": cirq.S}


def kraus_ops(name: str, p: float) -> list:
    if name == "amplitude_damping":
        return [np.array([[1, 0], [0, 1 - p]]), np.array([[0, np.sqrt(p)], [0, 0]])]   # BUG: 1 - p, not sqrt(1 - p)
    if name == "phase_damping":
        return [np.array([[1, 0], [0, np.sqrt(1 - p)]]), np.array([[0, 0], [0, np.sqrt(p)]])]
    if name == "depolarising":
        return [np.sqrt(1 - p) * I2] + [np.sqrt(p / 3) * P for P in (X, Y, Z)]
    if name == "bit_flip":
        return [np.sqrt(1 - p) * I2, np.sqrt(p) * X]
    raise KeyError(name)


def _prepare(inp):
    ops = []
    for op in common.INPUTS[inp]:
        if op[0] in GATES:
            ops.append(GATES[op[0]](Q[0]))
        elif op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[0]))
        else:
            ops.append(cirq.rz(op[1]).on(Q[0]))
    return ops


def input_state(inp) -> np.ndarray:
    return DM.simulate(cirq.Circuit(_prepare(inp)), qubit_order=Q[:1]).final_density_matrix


def apply(name, p, inp) -> np.ndarray:
    return common.apply_kraus(kraus_ops(name, p), input_state(inp))


def native(name, p, inp) -> np.ndarray:
    c = cirq.Circuit(_prepare(inp) + [NATIVE[name](p).on(Q[0])])
    return DM.simulate(c, qubit_order=Q[:1]).final_density_matrix


def dilation(g, inp) -> np.ndarray:
    c = cirq.Circuit(_prepare(inp) + [cirq.ry(common.dilation_angle(g)).on(Q[1]).controlled_by(Q[0]),
                                      cirq.CNOT(Q[1], Q[0])])
    psi = cirq.Simulator(dtype=np.complex128).simulate(c, qubit_order=Q).final_state_vector
    return cirq.density_matrix_from_state_vector(psi, indices=[0])

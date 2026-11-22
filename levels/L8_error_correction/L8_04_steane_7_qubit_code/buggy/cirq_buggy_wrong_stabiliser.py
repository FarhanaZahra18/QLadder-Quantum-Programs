"""L8-04 BUGGY (cirq): wrong_stabiliser.

The third stabiliser is measured on qubits 0, 2, 4, 5 instead of 0, 2, 4, 6. That operator is not a
stabiliser of the code, so its value on a code state is not +1, and errors on some qubits are decoded wrongly.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l8_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)
SIM = cirq.Simulator(dtype=np.complex128)
SUPPORTS = ((3, 4, 5, 6), (1, 2, 5, 6), (0, 2, 4, 5))            # BUG: last stabiliser has qubit 5, not 6
PAULI = {"x": cirq.X, "y": cirq.Y, "z": cirq.Z}


def encode(theta) -> list:
    ops = [cirq.ry(theta).on(Q[2]), cirq.CNOT(Q[2], Q[4]), cirq.CNOT(Q[2], Q[5])]
    for pivot, support in common.PIVOTS.items():
        ops.append(cirq.H(Q[pivot]))
        ops += [cirq.CNOT(Q[pivot], Q[q]) for q in support if q != pivot]
    return ops


def _state(ops):
    return SIM.simulate(cirq.Circuit(ops + [cirq.I(q) for q in Q]), qubit_order=Q).final_state_vector


def syndrome(theta, kind=None, qubit=0):
    psi = _state(encode(theta) + ([PAULI[kind](Q[qubit])] if kind else []))
    qmap = {q: i for i, q in enumerate(Q)}

    def bit(k, s):
        ps = cirq.PauliString({Q[q]: PAULI[k] for q in s})
        return ps.expectation_from_state_vector(psi, qmap).real < -0.5
    return [bit("z", s) for s in SUPPORTS], [bit("x", s) for s in SUPPORTS]


def success(theta, kind=None, qubit=0) -> float:
    z_bits, x_bits = syndrome(theta, kind, qubit)
    fix_x, fix_z = common.decode_syndrome(z_bits), common.decode_syndrome(x_bits)
    ops = encode(theta) + ([PAULI[kind](Q[qubit])] if kind else [])
    ops += [cirq.X(Q[fix_x])] if fix_x is not None else []
    ops += [cirq.Z(Q[fix_z])] if fix_z is not None else []
    ops += cirq.inverse(encode(theta))                            # undo the encoding (includes RY(-theta))
    p = np.abs(_state(list(ops))) ** 2
    return float(p.reshape([2] * common.N)[:, :, 0].sum())


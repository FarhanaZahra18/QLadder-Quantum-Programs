"""L3-10 BUGGY (cirq): signs_dropped.

The angle tree is built from |v| instead of v, so every amplitude comes out POSITIVE.
Probabilities are still exactly right, and non-negative targets are prepared perfectly.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(v=(3, -1, 2, -5)) -> cirq.Circuit:
    levels = common.tree_angles(np.abs(v))  # BUG: signs dropped; tree built from |amplitudes|
    q = cirq.LineQubit.range(len(levels))
    ops = []
    for k, level in enumerate(levels):
        for prefix, theta in level.items():
            if k == 0:
                ops.append(cirq.ry(theta)(q[0]))
            else:
                ops.append(cirq.ry(theta)(q[k]).controlled_by(*q[:k], control_values=[int(b) for b in prefix]))
    return cirq.Circuit(ops)


def prepared_state(v):
    q = cirq.LineQubit.range(int(np.log2(len(v))))
    return cirq.Simulator(dtype=np.complex128).simulate(build_circuit(v), qubit_order=q).final_state_vector

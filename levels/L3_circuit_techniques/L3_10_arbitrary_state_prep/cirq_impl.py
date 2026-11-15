"""L3-10 Arbitrary state preparation by hand (Cirq).
Controlled rotation on a prefix: cirq.ry(theta)(q[k]).controlled_by(*q[:k], control_values=[...]).
Simulated in complex128 (Cirq's default is complex64).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l3_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(v=(3, -1, 2, -5)) -> cirq.Circuit:
    levels = common.tree_angles(v)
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


if __name__ == "__main__":
    print(build_circuit())
    print("target              | rotations | fidelity | prepared amplitudes")
    for name, v in common.TARGETS.items():
        s = prepared_state(v)
        print(f"{name:19} | {len(v) - 1:9} | {common.fidelity(s, common.normalise(v)):.6f} | {np.round(s.real, 3)}")

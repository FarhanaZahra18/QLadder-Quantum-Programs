"""L3-10 Arbitrary state preparation by hand (Qiskit).

Builds the state with amplitudes v (real, any sign, qubit-0-first) from RY rotations:
qubit 0 gets one plain RY; qubit k gets one RY per prefix of qubits 0..k-1, controlled
on exactly that prefix (open/closed controls, L3-02).  2^n - 1 rotations in total.
Angles come from common.tree_angles. Same job as StatePreparation in L3-09, built ourselves.
!! ctrl_state is little-endian (L3-02), so the prefix string is reversed.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l3_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(v=(3, -1, 2, -5)) -> QuantumCircuit:
    levels = common.tree_angles(v)
    n = len(levels)
    qc = QuantumCircuit(n)
    for k, level in enumerate(levels):
        for prefix, theta in level.items():
            if k == 0:
                qc.ry(theta, 0)
            else:
                qc.append(RYGate(theta).control(k, ctrl_state=prefix[::-1], annotated=True), list(range(k)) + [k])
    return qc


def prepared_state(v):
    return Statevector.from_instruction(build_circuit(v)).reverse_qargs().data


if __name__ == "__main__":
    print(build_circuit().draw())
    print("target              | rotations | fidelity | prepared amplitudes")
    for name, v in common.TARGETS.items():
        s = prepared_state(v)
        print(f"{name:19} | {len(v) - 1:9} | {common.fidelity(s, common.normalise(v)):.6f} | {np.round(s.real, 3)}")

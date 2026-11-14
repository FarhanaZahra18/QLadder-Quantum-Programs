"""BUGGY VARIANT of L2-09 (Qiskit).

Bug: wrong first angle, cos(theta/2) = sqrt(1/3) instead of sqrt(2/3) (the two are easy to mix up).
q0 = 1 now happens 2/3 of the time, so "100" shows up ~67% instead of ~33%.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l2_09_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

THETA = 2 * np.arccos(np.sqrt(1 / 3))  # BUG: should be np.sqrt(2 / 3)


def build_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(3)
    qc.ry(THETA, 0)
    qc.x(0)
    qc.cry(np.pi / 2, 0, 1)  # acts only when (flipped) q0 = 1, i.e. original q0 = 0
    qc.x(0)
    qc.x(2)
    qc.cx(0, 2)
    qc.cx(1, 2)
    return qc


def statevector() -> np.ndarray:
    return Statevector.from_instruction(build_circuit()).reverse_qargs().data


def sample(shots: int = 3000, seed: int | None = 42) -> dict[str, int]:
    qc = build_circuit()
    qc.measure_all()
    counts = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    return {k[::-1]: v for k, v in counts.items()}


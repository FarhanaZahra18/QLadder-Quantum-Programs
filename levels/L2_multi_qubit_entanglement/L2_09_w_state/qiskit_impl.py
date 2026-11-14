"""L2-09 W state (Qiskit).

W = (|100> + |010> + |001>) / sqrt(3): exactly one qubit is 1, but nobody knows which.
Recipe (qubit-0-first):
  1. RY(theta) on q0 with cos(theta/2) = sqrt(2/3)  ->  q0 = 1 with probability 1/3
  2. if q0 = 0: H-like split of q1 (controlled-RY(pi/2), control on 0)
  3. q2 = 1 XOR q0 XOR q1  (X then two CNOTs): gives 1 only when q0 = q1 = 0
Unlike GHZ, W stays entangled after you lose a qubit.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l2_09_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

THETA = 2 * np.arccos(np.sqrt(2 / 3))  # P(q0 = 1) = sin^2(theta/2) = 1/3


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


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print(build_circuit().draw())
    print("Statevector:", statevector())
    print("Counts:", sample(), "  <- 100, 010, 001, each ~1/3")
    print("Lose qubit 2 (reads 0): concurrence of the rest =",
          round(common.concurrence_after_last_qubit_reads_0(statevector()), 3), "  (GHZ would give 0)")

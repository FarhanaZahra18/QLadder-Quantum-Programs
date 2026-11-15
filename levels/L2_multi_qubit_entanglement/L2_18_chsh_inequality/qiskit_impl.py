"""L2-18 CHSH inequality test (Qiskit).

Alice and Bob share |Phi+> and each measure along one of two angles (X-Z plane; RY(-angle) then Z).
Correlation E(a, b) = <Z (x) Z> after the rotations = cos(a - b).
CHSH:  S = E(a,b) - E(a,b') + E(a',b) + E(a',b')
  * Any classical / local-hidden-variable model:  |S| <= 2
  * Quantum (|Phi+>, optimal angles):             S = 2*sqrt(2) ~ 2.83   (Tsirelson bound)
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.primitives import StatevectorSampler
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l2_18_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(alice_angle: float = 0.0, bob_angle: float = np.pi / 4) -> QuantumCircuit:
    qc = QuantumCircuit(2)
    qc.h(0)
    qc.cx(0, 1)              # |Phi+>
    qc.ry(-alice_angle, 0)   # measurement directions rotated onto Z
    qc.ry(-bob_angle, 1)
    return qc


def correlation(a: float, b: float) -> float:
    """Exact E(a, b) from the statevector."""
    return float(Statevector.from_instruction(build_circuit(a, b)).expectation_value(SparsePauliOp("ZZ")).real)


def sampled_correlation(a: float, b: float, shots: int = 2000, seed: int | None = 42) -> float:
    qc = build_circuit(a, b)
    qc.measure_all()
    counts = StatevectorSampler(seed=seed).run([qc], shots=shots).result()[0].data.meas.get_counts()
    same = counts.get("00", 0) + counts.get("11", 0)
    return (2 * same - shots) / shots   # P(same) - P(different)


def S(angles: dict = common.OPTIMAL, sampled: bool = False) -> float:
    return common.chsh(sampled_correlation if sampled else correlation, angles)


if __name__ == "__main__":
    print(build_circuit().draw())
    print(f"Best classical strategy:    S = {common.best_classical_s()}")
    print(f"Quantum, exact:             S = {S():.4f}   (2*sqrt(2) = {2 * np.sqrt(2):.4f})")
    print(f"Quantum, 2000 shots/pair:   S = {S(sampled=True):.4f}")

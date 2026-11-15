"""L2-18 CHSH inequality test (Cirq).

E(a, b) = <Z (x) Z> on |Phi+> after ry(-a), ry(-b). Classical |S| <= 2; quantum reaches 2*sqrt(2).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l2_18_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

Q = cirq.LineQubit.range(2)


def build_circuit(alice_angle: float = 0.0, bob_angle: float = np.pi / 4) -> cirq.Circuit:
    a, b = Q
    return cirq.Circuit(cirq.H(a), cirq.CNOT(a, b), cirq.ry(-alice_angle)(a), cirq.ry(-bob_angle)(b))


def correlation(a: float, b: float) -> float:
    zz = cirq.Z(Q[0]) * cirq.Z(Q[1])
    (val,) = cirq.Simulator().simulate_expectation_values(build_circuit(a, b), observables=[zz])
    return float(val.real)


def sampled_correlation(a: float, b: float, shots: int = 2000, seed: int | None = 42) -> float:
    c = build_circuit(a, b) + cirq.measure(*Q, key="m")
    m = cirq.Simulator(seed=seed).run(c, repetitions=shots).measurements["m"]
    return float(np.mean(np.where(m[:, 0] == m[:, 1], 1, -1)))


def S(angles: dict = common.OPTIMAL, sampled: bool = False) -> float:
    return common.chsh(sampled_correlation if sampled else correlation, angles)


if __name__ == "__main__":
    print(build_circuit())
    print(f"Best classical strategy:    S = {common.best_classical_s()}")
    print(f"Quantum, exact:             S = {S():.4f}   (2*sqrt(2) = {2 * np.sqrt(2):.4f})")
    print(f"Quantum, 2000 shots/pair:   S = {S(sampled=True):.4f}")

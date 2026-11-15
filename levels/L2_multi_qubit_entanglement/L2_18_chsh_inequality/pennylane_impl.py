"""L2-18 CHSH inequality test (PennyLane).

E(a, b) = <Z (x) Z> on |Phi+> after RY(-a), RY(-b). Classical |S| <= 2; quantum reaches 2*sqrt(2).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_18_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def _ops(a: float, b: float) -> None:
    qml.Hadamard(wires=0)
    qml.CNOT(wires=[0, 1])
    qml.RY(-a, wires=0)
    qml.RY(-b, wires=1)


def correlation(a: float, b: float) -> float:
    dev = qml.device("default.qubit", wires=2)

    @qml.qnode(dev)
    def circuit():
        _ops(a, b)
        return qml.expval(qml.PauliZ(0) @ qml.PauliZ(1))

    return float(circuit())


def sampled_correlation(a: float, b: float, shots: int = 2000, seed: int | None = 42) -> float:
    dev = qml.device("default.qubit", wires=2, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops(a, b)
        return qml.sample(wires=[0, 1])

    s = np.asarray(circuit()).reshape(shots, 2)
    return float(np.mean(np.where(s[:, 0] == s[:, 1], 1, -1)))


def S(angles: dict = common.OPTIMAL, sampled: bool = False) -> float:
    return common.chsh(sampled_correlation if sampled else correlation, angles)


if __name__ == "__main__":
    print(f"Best classical strategy:    S = {common.best_classical_s()}")
    print(f"Quantum, exact:             S = {S():.4f}   (2*sqrt(2) = {2 * np.sqrt(2):.4f})")
    print(f"Quantum, 2000 shots/pair:   S = {S(sampled=True):.4f}")

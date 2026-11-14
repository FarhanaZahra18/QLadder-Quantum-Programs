"""L2-09 W state (PennyLane).  (|100> + |010> + |001>)/sqrt(3)

qml.CRY(angle, wires=[control, target]); control-on-0 is done by wrapping in X gates.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l2_09_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)

THETA = 2 * np.arccos(np.sqrt(2 / 3))


def _ops() -> None:
    qml.RY(THETA, wires=0)
    qml.PauliX(wires=0)
    qml.CRY(np.pi / 2, wires=[0, 1])
    qml.PauliX(wires=0)
    qml.PauliX(wires=2)
    qml.CNOT(wires=[0, 2])
    qml.CNOT(wires=[1, 2])


def statevector() -> np.ndarray:
    dev = qml.device("default.qubit", wires=3)

    @qml.qnode(dev)
    def circuit():
        _ops()
        return qml.state()

    return np.asarray(circuit())


def sample(shots: int = 3000, seed: int | None = 42) -> dict[str, int]:
    dev = qml.device("default.qubit", wires=3, seed=seed)

    @qml.set_shots(shots)
    @qml.qnode(dev)
    def circuit():
        _ops()
        return qml.counts(wires=[0, 1, 2])

    return {str(k): int(v) for k, v in circuit().items()}


if __name__ == "__main__":
    np.set_printoptions(precision=3, suppress=True)
    print("Statevector:", statevector())
    print("Counts:", sample(), "  <- 100, 010, 001, each ~1/3")
    print("Lose qubit 2 (reads 0): concurrence of the rest =",
          round(common.concurrence_after_last_qubit_reads_0(statevector()), 3), "  (GHZ would give 0)")

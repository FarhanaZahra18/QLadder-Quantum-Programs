"""L7-02 Noise channels (PennyLane). Same hand-written Kraus channels as qiskit_impl.py, applied with
qml.QubitChannel on the mixed-state simulator, and compared with qml.BitFlip / qml.PhaseFlip /
qml.DepolarizingChannel (PennyLane's depolarising p means p/3 for each of X, Y, Z: the same as ours).
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.mixed", wires=1)
BUILTIN = {"bit_flip": qml.BitFlip, "phase_flip": qml.PhaseFlip, "depolarising": qml.DepolarizingChannel}


def kraus(name: str, p: float):
    if name == "bit_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.X]
    if name == "phase_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.Z]
    q = np.sqrt(p / 3)
    return [np.sqrt(1 - p) * common.I2, q * common.X, q * common.Y, q * common.Z]


@qml.qnode(dev)
def _apply(rho, kraus_ops):
    qml.QubitDensityMatrix(rho, wires=0)
    qml.QubitChannel(kraus_ops, wires=0)
    return qml.density_matrix(wires=0)


@qml.qnode(dev)
def _builtin(rho, name, p):
    qml.QubitDensityMatrix(rho, wires=0)
    BUILTIN[name](p, wires=0)
    return qml.density_matrix(wires=0)


def apply(name: str, p: float, rho) -> np.ndarray:
    return np.asarray(_apply(rho, kraus(name, p)))


def builtin(name: str, p: float, rho) -> np.ndarray:
    return np.asarray(_builtin(rho, name, p))


def error_rate(p: float) -> float:
    return float(np.real(apply("bit_flip", p, common.STATES["|0>"])[1, 1]))


if __name__ == "__main__":
    for name in common.CHANNELS:
        for p in common.PS[1:]:
            rho = apply(name, p, common.STATES["generic"])
            print(f"{name:12} p {p:.2f}: Bloch {np.round(common.bloch(rho), 3)} | Tr {np.real(np.trace(rho)):.3f} | "
                  f"matches built-in {np.allclose(rho, builtin(name, p, common.STATES['generic']))}")

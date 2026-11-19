"""L7-02 Noise channels (Cirq). Same hand-written Kraus channels as qiskit_impl.py, applied with
cirq.KrausChannel(..., validate=True) on cirq.DensityMatrixSimulator, and compared with cirq.bit_flip / cirq.phase_flip /
cirq.depolarize (Cirq's depolarise p means p/3 for each of X, Y, Z: the same as ours).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)
BUILTIN = {"bit_flip": cirq.bit_flip, "phase_flip": cirq.phase_flip, "depolarising": cirq.depolarize}


def kraus(name: str, p: float):
    if name == "bit_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.X]
    if name == "phase_flip":
        return [np.sqrt(1 - p) * common.I2, np.sqrt(p) * common.Z]
    q = np.sqrt(p / 3)
    return [np.sqrt(1 - p) * common.I2, q * common.X, q * common.Y, q * common.Z]


def _run(op, rho) -> np.ndarray:
    return SIM.simulate(cirq.Circuit(op), initial_state=np.asarray(rho, dtype=np.complex128),
                        qubit_order=[Q]).final_density_matrix


def apply(name: str, p: float, rho) -> np.ndarray:
    return _run(cirq.KrausChannel(kraus(name, p), validate=True).on(Q), rho)


def builtin(name: str, p: float, rho) -> np.ndarray:
    return _run(BUILTIN[name](p).on(Q), rho)


def error_rate(p: float) -> float:
    return float(np.real(apply("bit_flip", p, common.STATES["|0>"])[1, 1]))


if __name__ == "__main__":
    for name in common.CHANNELS:
        for p in common.PS[1:]:
            rho = apply(name, p, common.STATES["generic"])
            print(f"{name:12} p {p:.2f}: Bloch {np.round(common.bloch(rho), 3)} | Tr {np.real(np.trace(rho)):.3f} | "
                  f"matches built-in {np.allclose(rho, builtin(name, p, common.STATES['generic']))}")

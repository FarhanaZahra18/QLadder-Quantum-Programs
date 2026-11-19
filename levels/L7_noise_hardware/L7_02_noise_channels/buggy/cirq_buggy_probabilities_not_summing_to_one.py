"""L7-02 BUGGY (cirq): probabilities_not_summing_to_one.

The depolarising channel gives each of X, Y, Z probability p instead of p/3, so the Kraus probabilities
add up to 1 + 2p and Tr(rho) grows to 1 + 2p. The Bloch vector still points the same way, p = 0 is
unaffected, and bit flip and phase flip are correct.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_02_common", Path(__file__).parent.parent / "common.py")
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
    q = np.sqrt(p)                          # BUG: each Pauli gets probability p, not p/3 (total 1 + 2p)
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


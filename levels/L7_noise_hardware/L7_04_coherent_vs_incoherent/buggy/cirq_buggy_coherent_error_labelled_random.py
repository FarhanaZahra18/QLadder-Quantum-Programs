"""L7-04 BUGGY (cirq): coherent_error_labelled_random.

The systematic over-rotation RX(eps) is modelled as a random bit flip with the same one-gate error
p = sin^2(eps/2). After one gate the two are indistinguishable, but over many gates the "coherent" error now
grows linearly, lowers the purity, and is classified as incoherent.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_04_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def coherent_error():
    return cirq.bit_flip(np.sin(common.EPS / 2) ** 2).on(Q)     # BUG: over-rotation modelled as a random flip


def incoherent_error():
    return cirq.bit_flip(common.P).on(Q)


def run(kind: str, n: int) -> np.ndarray:
    error = coherent_error if kind == "coherent" else incoherent_error
    ops = [cirq.I(Q)]
    for _ in range(n):
        ops += [cirq.X(Q), error()]
    return SIM.simulate(cirq.Circuit(ops), qubit_order=[Q]).final_density_matrix


def table():
    return {kind: {n: common.infidelity(run(kind, n), n) for n in common.NS} for kind in ("coherent", "incoherent")}


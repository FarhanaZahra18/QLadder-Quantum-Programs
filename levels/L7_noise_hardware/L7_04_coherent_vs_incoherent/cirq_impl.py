"""L7-04 Coherent vs incoherent errors (Cirq). Same experiment as qiskit_impl.py on DensityMatrixSimulator:
coherent error cirq.rx(eps), incoherent error cirq.bit_flip(p).
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit(0)
SIM = cirq.DensityMatrixSimulator(dtype=np.complex128)


def coherent_error():
    return cirq.rx(common.EPS).on(Q)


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


if __name__ == "__main__":
    print(cirq.Circuit([cirq.X(Q), coherent_error(), cirq.X(Q), coherent_error()]))
    t = table()
    for kind in t:
        print(f"{kind}: 1-F {[round(t[kind][n], 4) for n in common.NS]} | exponent {common.growth_exponent(t[kind]):.2f}"
              f" -> {common.classify(t[kind])}")

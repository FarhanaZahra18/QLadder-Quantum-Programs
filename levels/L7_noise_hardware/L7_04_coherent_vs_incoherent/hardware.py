"""L7-04 on real hardware: coherent vs incoherent error growth on a real qubit.

For N = 1 ... 32 repeated X gates (barriers stop the compiler from merging them):
    plain_N   X^N                           the device's own error
    coh_N     (X, RX(eps))^N                 a deliberate coherent over-rotation
    odd_N     X^(N+1)                        one extra flip
A bit flip with probability p after every X only changes the PARITY of flips, so its exact result is
plain_N and odd_N mixed with weight P(odd number of flips) = (1 - (1 - 2p)^N) / 2.
Excess infidelity = infidelity minus that of plain_N (removes readout and gate errors of the device).
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np
from qiskit import QuantumCircuit

SHOTS = 4096
SAME_LAYOUT = True
common = hw.sibling(__file__, "common")


def chain(n_x: int, eps: float | None = None) -> QuantumCircuit:
    qc = QuantumCircuit(1)
    for _ in range(n_x):
        qc.x(0)
        if eps is not None:
            qc.rx(eps, 0)
        qc.barrier()
    qc.measure_all()
    return qc


def circuits() -> dict:
    out = {}
    for n in common.NS:
        out[f"plain_{n}"] = chain(n)
        out[f"coh_{n}"] = chain(n, common.EPS)
        out[f"odd_{n}"] = chain(n + 1)
    return out


def p_wrong(c: dict, n: int) -> float:
    """P(not the ideal outcome of N X gates): ideal is 0 for even N, 1 for odd N."""
    return 1 - hw.prob(c, str(n % 2))


def analyse(run: dict) -> dict:
    coh, inc, base = {}, {}, {}
    for n in common.NS:
        b = p_wrong(hw.counts(run, f"plain_{n}"), n)
        w = (1 - (1 - 2 * common.P) ** n) / 2
        incoherent = (1 - w) * b + w * p_wrong(hw.counts(run, f"odd_{n}"), n)
        base[n] = b
        coh[n] = max(p_wrong(hw.counts(run, f"coh_{n}"), n) - b, 1e-4)
        inc[n] = max(incoherent - b, 1e-4)
    return {"device baseline": base, "coherent excess": coh, "incoherent excess": inc,
            "coherent exponent": common.growth_exponent(coh), "incoherent exponent": common.growth_exponent(inc),
            "coherent classified as": common.classify(coh), "incoherent classified as": common.classify(inc)}


if __name__ == "__main__":
    hw.show(__file__, analyse)

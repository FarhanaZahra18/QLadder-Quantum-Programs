"""L7-10 BUGGY (cirq): missing_cnot.

The CNOT is left out, so the circuit makes |+>|0> instead of a Bell state. P(00) is still 0.5,
but P(11) is 0 and P(10) is 0.5.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)


def bell() -> cirq.Circuit:
    return cirq.Circuit([cirq.H(Q[0])])          # BUG: CNOT missing, so no entanglement


def ideal_probs() -> dict:
    psi = cirq.Simulator(dtype=np.complex128).simulate(bell(), qubit_order=Q).final_state_vector
    return {b: float(abs(a) ** 2) for b, a in zip(common.IDEAL, psi)}             # q0-first


def report() -> dict:
    run = common.load_hardware()
    out = {"ideal": ideal_probs(), "run": run}
    if run:
        out["hardware"] = common.probs_from_counts(run["counts"])
        out["tvd"] = common.tvd(out["hardware"], out["ideal"])
    return out


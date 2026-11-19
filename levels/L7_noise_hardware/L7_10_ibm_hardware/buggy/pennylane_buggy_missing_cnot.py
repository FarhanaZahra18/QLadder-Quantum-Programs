"""L7-10 BUGGY (pennylane): missing_cnot.

The CNOT is left out, so the circuit makes |+>|0> instead of a Bell state. P(00) is still 0.5,
but P(11) is 0 and P(10) is 0.5.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_10_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)


@qml.qnode(dev)
def bell():
    qml.Hadamard(wires=0)
    pass                                   # BUG: CNOT missing, so no entanglement
    return qml.probs(wires=[0, 1])                                                # q0-first


def ideal_probs() -> dict:
    return {b: float(p) for b, p in zip(common.IDEAL, bell())}


def report() -> dict:
    run = common.load_hardware()
    out = {"ideal": ideal_probs(), "run": run}
    if run:
        out["hardware"] = common.probs_from_counts(run["counts"])
        out["tvd"] = common.tvd(out["hardware"], out["ideal"])
    return out


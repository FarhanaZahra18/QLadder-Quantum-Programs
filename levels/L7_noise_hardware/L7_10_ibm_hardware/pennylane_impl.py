"""L7-10 Run on IBM hardware (PennyLane): same Bell circuit on default.qubit, compared with the saved run.

PennyLane can also send circuits to IBM through the pennylane-qiskit plugin (qiskit.remote device).
That is not used here: the one hardware run is shared through hardware_counts.json.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)


@qml.qnode(dev)
def bell():
    qml.Hadamard(wires=0)
    qml.CNOT(wires=[0, 1])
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


if __name__ == "__main__":
    print(qml.draw(bell)())
    r = report()
    print("ideal (q0-first):", r["ideal"])
    if r["run"] is not None:
        print("hardware probabilities:", {b: round(v, 4) for b, v in r["hardware"].items()}, "| TVD", round(r["tvd"], 4))

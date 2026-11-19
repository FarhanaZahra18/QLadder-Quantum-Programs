"""L7-10 Run on IBM hardware (Cirq): same Bell circuit on the simulator, compared with the saved run.

Cirq targets Google hardware, which is not publicly available, so Cirq only simulates here.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)


def bell() -> cirq.Circuit:
    return cirq.Circuit([cirq.H(Q[0]), cirq.CNOT(Q[0], Q[1])])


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


if __name__ == "__main__":
    print(bell())
    r = report()
    print("ideal (q0-first):", r["ideal"])
    if r["run"] is not None:
        print("hardware probabilities:", {b: round(v, 4) for b, v in r["hardware"].items()}, "| TVD", round(r["tvd"], 4))

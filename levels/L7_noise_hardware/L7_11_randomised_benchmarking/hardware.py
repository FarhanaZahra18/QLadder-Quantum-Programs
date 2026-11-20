"""L7-11 on real hardware: randomised benchmarking of one real qubit.

Sequences of up to 1500 random Cliffords (barriers keep the compiler from merging them), 5 random
sequences per length. Each Clifford compiles to rz and at most two sx gates on IBM Heron. The fitted
error per Clifford is compared with IBM's own reported sx error for the same qubit.
The curve does not flatten by m = 1500 (the qubit is good), so a free fit of the floor B is poorly
determined. The main estimate therefore fixes B = 1/2, the floor for one qubit; the free fit is reported too.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np

SHOTS = 1024
SAME_LAYOUT = True
common = hw.sibling(__file__, "common")
impl = hw.sibling(__file__, "qiskit_impl")
HW_LENGTHS = (1, 100, 300, 600, 1000, 1500)
HW_SEEDS = range(5)


def circuits() -> dict:
    out = {}
    for m in HW_LENGTHS:
        for s in HW_SEEDS:
            qc = impl.build_circuit(common.random_sequence(m, s))
            qc.measure_all()
            out[f"m{m}_s{s}"] = qc
    return out


def analyse(run: dict) -> dict:
    curve = {m: float(np.mean([hw.prob(hw.counts(run, f"m{m}_s{s}"), "0") for s in HW_SEEDS])) for m in HW_LENGTHS}
    A, p, B = common.fit_decay(list(curve), list(curve.values()))
    ms = np.array(list(curve), float)
    p_fixed = float(np.exp(np.polyfit(ms, np.log(np.array(list(curve.values())) - 0.5), 1)[0]))      # B = 1/2
    r = common.error_per_clifford(p_fixed)
    longest = run["circuits"][f"m{HW_LENGTHS[-1]}_s0"]
    sx_per_clifford = longest["ops"].get("sx", 0) / (HW_LENGTHS[-1] + 1)
    qubit = longest["physical_qubits"][0]
    return {"physical qubit": qubit, "P(0) by length": curve, "free fit A, p, B": [A, p, B],
            "error per Clifford, free fit": common.error_per_clifford(p), "p with B = 1/2": p_fixed,
            "error per Clifford": r, "sx gates per Clifford": sx_per_clifford,
            "error per sx gate (ours)": r / sx_per_clifford if sx_per_clifford else None,
            "IBM reported sx error": longest["qubit_properties"][str(qubit)].get("sx_error")}


if __name__ == "__main__":
    hw.show(__file__, analyse)

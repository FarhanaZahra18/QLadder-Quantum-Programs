"""L7-14 on real hardware: a Quantum Volume test of widths 2, 3 and 4 (100 model circuits each, 100 shots,
as in IBM's protocol). Each circuit's measured heavy-output probability uses the ideal heavy set from the
simulation. Width n passes if mean HOP - 2 standard errors > 2/3.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np

SHOTS = 100
common = hw.sibling(__file__, "common")
impl = hw.sibling(__file__, "qiskit_impl")


def circuits() -> dict:
    out = {}
    for n in common.WIDTHS:
        for s in range(common.CIRCUITS):
            qc = impl.model_circuit(n, s)
            qc.measure_all()
            out[f"w{n}_s{s}"] = qc
    return out


def analyse(run: dict) -> dict:
    widths = {}
    for n in common.WIDTHS:
        hops = []
        for s in range(common.CIRCUITS):
            ideal = impl.ideal_probs(n, s)
            c = hw.counts(run, f"w{n}_s{s}")
            measured = np.array([hw.prob(c, format(k, f"0{n}b")) for k in range(2 ** n)])
            hops.append(common.hop(measured, ideal))
        mean, se, ok = common.passes(hops)
        cz = np.mean([run["circuits"][f"w{n}_s{s}"]["ops"].get("cz", 0) for s in range(common.CIRCUITS)])
        widths[n] = {"mean HOP": mean, "2 sigma": 2 * se, "pass": ok, "CZ per circuit": float(cz)}
    return {"widths": widths, "QV": common.quantum_volume({n: w["pass"] for n, w in widths.items()})}


if __name__ == "__main__":
    hw.show(__file__, analyse)

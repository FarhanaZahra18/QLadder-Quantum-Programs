"""L7-08 on real hardware: run the redundant circuit and its optimised version.

Compiled with optimization level 0, so IBM's compiler does not remove the redundant gates itself. The
optimised circuit is shorter on the device, and both should give the ideal distribution.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 4096
OPTIMIZATION_LEVEL = 0
SAME_LAYOUT = True
impl = hw.sibling(__file__, "qiskit_impl")
common = hw.sibling(__file__, "common")


def circuits() -> dict:
    before = impl.to_circuit(common.PROGRAM)
    after = impl.optimise(before)
    before.measure_all()
    after.measure_all()
    return {"before": before, "after": after}


def analyse(run: dict) -> dict:
    ideal = hw.ideal_probs(impl.to_circuit(common.PROGRAM))
    out = {}
    for name in ("before", "after"):
        rec = run["circuits"][name]
        out[name] = {"compiled depth": rec["depth"], "compiled cz": rec["ops"].get("cz", 0),
                     "TVD from ideal": hw.tvd(hw.probs(rec["counts"]), ideal)}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)

"""L7-07 on real hardware: run the original program and our hand-routed version (with SWAPs).

The routed circuit ends with the logical qubits on other wires (final layout [1, 2, 0, 3]), so its counts
must be relabelled: logical qubit l is read from wire layout[l]. After that both should match the ideal.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
common = hw.sibling(__file__, "common")


def circuits() -> dict:
    original = impl.to_circuit(common.PROGRAM)
    original.measure_all()
    routed_ops, _ = common.route()
    routed = impl.to_circuit(routed_ops)
    routed.measure_all()
    return {"original": original, "routed": routed}


def relabel(c: dict, layout) -> dict:
    out = {}
    for k, v in c.items():
        kk = "".join(k[layout[l]] for l in range(len(layout)))
        out[kk] = out.get(kk, 0) + v
    return out


def analyse(run: dict) -> dict:
    _, layout = common.route()
    ideal = hw.ideal_probs(impl.to_circuit(common.PROGRAM))
    original = hw.probs(hw.counts(run, "original"))
    routed_raw = hw.probs(hw.counts(run, "routed"))
    routed = hw.probs(relabel(hw.counts(run, "routed"), layout))
    return {"final layout": layout, "TVD original vs ideal": hw.tvd(original, ideal),
            "TVD routed (relabelled) vs ideal": hw.tvd(routed, ideal),
            "TVD routed (NOT relabelled) vs ideal": hw.tvd(routed_raw, ideal),
            "compiled two-qubit gates": {n: run["circuits"][n]["ops"].get("cz", 0) for n in ("original", "routed")}}


if __name__ == "__main__":
    hw.show(__file__, analyse)

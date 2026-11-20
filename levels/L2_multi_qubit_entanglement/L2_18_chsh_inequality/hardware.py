"""L2-18 on real hardware: a CHSH test on a real device. S > 2 rules out every local-hidden-variable model.

Four circuits, one per angle pair. E = P(same) - P(different). Noise lowers S below 2 sqrt(2) = 2.83.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
common = hw.sibling(__file__, "common")
A = common.OPTIMAL
PAIRS = {"a_b": (A["a"], A["b"]), "a_b2": (A["a"], A["b2"]), "a2_b": (A["a2"], A["b"]), "a2_b2": (A["a2"], A["b2"])}


def circuits() -> dict:
    out = {}
    for name, (a, b) in PAIRS.items():
        qc = impl.build_circuit(a, b)
        qc.measure_all()
        out[name] = qc
    return out


def analyse(run: dict) -> dict:
    E = {name: hw.expect_z(hw.counts(run, name), [0, 1]) for name in PAIRS}
    s = E["a_b"] - E["a_b2"] + E["a2_b"] + E["a2_b2"]
    return {"E": E, "S": s, "classical bound": 2.0, "quantum maximum": 2 * 2 ** 0.5}


if __name__ == "__main__":
    hw.show(__file__, analyse)

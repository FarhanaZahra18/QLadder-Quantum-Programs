"""L2-06 on real hardware: the Bell state |Phi+>. Ideally only 00 and 11; on a device a little 01 and 10."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")


def circuits() -> dict:
    qc = impl.build_circuit()
    qc.measure_all()
    return {"bell": qc}


def analyse(run: dict) -> dict:
    p = hw.probs(hw.counts(run, "bell"))
    ideal = {"00": 0.5, "11": 0.5}
    return {"P(00)": p.get("00", 0.0), "P(11)": p.get("11", 0.0), "P(01) + P(10)": p.get("01", 0.0) + p.get("10", 0.0),
            "TVD from ideal": hw.tvd(p, ideal),
            "correlation <ZZ>": hw.expect_z(hw.counts(run, "bell"), [0, 1])}


if __name__ == "__main__":
    hw.show(__file__, analyse)

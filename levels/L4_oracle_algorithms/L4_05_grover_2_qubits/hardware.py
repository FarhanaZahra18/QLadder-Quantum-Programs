"""L4-05 on real hardware: one Grover iteration for each of the 4 marked items. Ideally P(w) = 1."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
MARKED = ("00", "01", "10", "11")


def circuits() -> dict:
    out = {}
    for w in MARKED:
        qc = impl.build_circuit(w)
        qc.measure_all()
        out[w] = qc
    return out


def analyse(run: dict) -> dict:
    out = {}
    for w in MARKED:
        c = hw.counts(run, w)
        out[w] = {"found": max(c, key=c.get), "P(marked)": hw.prob(c, w)}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)

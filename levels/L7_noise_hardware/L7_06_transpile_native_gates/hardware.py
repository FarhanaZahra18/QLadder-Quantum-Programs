"""L7-06 on real hardware: the same program compiled for a REAL device and run there.

IBM Heron devices use rz, sx, x and cz as native gates (not cx as in the toy target of qiskit_impl),
on a heavy-hex qubit layout. The saved run records the compiled gate counts and depth.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
NATIVE_IBM = {"rz", "sx", "x", "cz", "measure", "id", "delay"}


def circuits() -> dict:
    qc = impl.program()
    qc.measure_all()
    return {"program": qc}


def analyse(run: dict) -> dict:
    rec = run["circuits"]["program"]
    p = hw.probs(rec["counts"])
    return {"compiled gates": rec["ops"], "compiled depth": rec["depth"], "physical qubits": rec["physical_qubits"],
            "TVD from ideal": hw.tvd(p, hw.ideal_probs(impl.program()))}


if __name__ == "__main__":
    hw.show(__file__, analyse)

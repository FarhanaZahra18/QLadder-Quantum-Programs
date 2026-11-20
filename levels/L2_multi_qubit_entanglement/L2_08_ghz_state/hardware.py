"""L2-08 on real hardware: GHZ states on 3 and 5 qubits. More qubits and CNOTs, more noise."""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
SIZES = (3, 5)


def circuits() -> dict:
    out = {}
    for n in SIZES:
        qc = impl.build_circuit(n)
        qc.measure_all()
        out[f"ghz_{n}"] = qc
    return out


def analyse(run: dict) -> dict:
    out = {}
    for n in SIZES:
        p = hw.probs(hw.counts(run, f"ghz_{n}"))
        out[f"GHZ-{n}"] = {"P(all 0)": p.get("0" * n, 0.0), "P(all 1)": p.get("1" * n, 0.0),
                           "P(all equal)": p.get("0" * n, 0.0) + p.get("1" * n, 0.0),
                           "TVD from ideal": hw.tvd(p, {"0" * n: 0.5, "1" * n: 0.5})}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)

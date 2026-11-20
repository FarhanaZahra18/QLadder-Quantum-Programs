"""L4-02 on real hardware: Deutsch-Jozsa for all six test functions, one query each.

Only the 3 input qubits are measured. Constant: P(000) = 1 ideally. Balanced: P(000) = 0 ideally.
x0 XOR (x1 AND x2) needs a Toffoli, which becomes several two-qubit gates on the device.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

from qiskit import ClassicalRegister

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
common = hw.sibling(__file__, "common")


def circuits() -> dict:
    out = {}
    for name in common.FUNCTIONS:
        qc = impl.build_circuit(name)
        qc.add_register(ClassicalRegister(common.N, "inputs"))
        qc.measure(range(common.N), range(common.N))
        out[name] = qc
    return out


def analyse(run: dict) -> dict:
    out = {}
    for name in common.FUNCTIONS:
        p0 = hw.prob(hw.counts(run, name), "0" * common.N)
        out[name] = {"P(000)": p0, "answer": "constant" if p0 > 0.5 else "balanced", "truth": common.kind(name)}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)

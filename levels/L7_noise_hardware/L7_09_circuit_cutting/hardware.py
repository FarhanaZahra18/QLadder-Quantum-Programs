"""L7-09 on real hardware: run both fragments of the cut circuit and the uncut circuit on a real device.

Upstream (2 qubits): measure q1 in the X, Y and Z bases (q0 always in Z) for <Z0 P1>; <Z0> comes from the
Z-basis run. Downstream (3 qubits): prepare |0>, |1>, |+>, |i> on the cut wire, measure <Z> on the last
qubit. Recombined with the same weights as qiskit_impl.recombine. Ideal <Z0 Z3> = -0.8188.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

from qiskit import QuantumCircuit

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
common = hw.sibling(__file__, "common")


def circuits() -> dict:
    a, b, c = common.A, common.B, common.C
    full = impl.build_circuit(a, b, c)
    full.measure_all()
    out = {"full": full}
    for basis in ("x", "y", "z"):
        qc = QuantumCircuit(2)
        qc.ry(a, 0)
        qc.ry(b, 1)
        qc.cz(0, 1)
        if basis == "x":
            qc.h(1)
        elif basis == "y":
            qc.sdg(1)
            qc.h(1)
        qc.measure_all()
        out[f"up_{basis}"] = qc
    for s in common.PREPS:
        qc = QuantumCircuit(3)
        if s == "1":
            qc.x(0)
        elif s in "+i":
            qc.h(0)
            if s == "i":
                qc.s(0)
        qc.ry(c, 0)
        qc.cx(0, 1)
        qc.cx(1, 2)
        qc.measure_all()
        out[f"down_{s}"] = qc
    return out


def analyse(run: dict) -> dict:
    up = {"I": hw.expect_z(hw.counts(run, "up_z"), [0])}
    for p in ("x", "y", "z"):
        up[p.upper()] = hw.expect_z(hw.counts(run, f"up_{p}"), [0, 1])
    down = {s: hw.expect_z(hw.counts(run, f"down_{s}"), [2]) for s in common.PREPS}
    return {"upstream": up, "downstream": down, "cut result": impl.recombine(up, down),
            "uncut result": hw.expect_z(hw.counts(run, "full"), [0, 3]), "ideal": common.by_hand()}


if __name__ == "__main__":
    hw.show(__file__, analyse)

"""L4-03 on real hardware: Bernstein-Vazirani recovers the hidden string in one query.

Ideally the measured string is s every time. Longer strings use more CNOTs (and routing), so more noise.
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
SECRETS = ("1", "10", "110", "1101", "10011")


def circuits() -> dict:
    return {s: impl.build_circuit(s) for s in SECRETS}


def analyse(run: dict) -> dict:
    out = {}
    for s in SECRETS:
        c = hw.counts(run, s)
        out[s] = {"recovered": max(c, key=c.get), "P(secret)": hw.prob(c, s)}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)

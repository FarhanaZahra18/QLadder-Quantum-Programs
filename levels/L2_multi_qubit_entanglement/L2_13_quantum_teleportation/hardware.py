"""L2-13 on real hardware: teleportation with real mid-circuit measurements and classical feed-forward.

Alice's two bits are measured in the middle of the circuit and Bob's X / Z corrections depend on them
(dynamic circuit). Bob then undoes the preparation, so he should read 0. Bits: m0, m1, Bob (q0-first).
"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("tools_hw", Path(__file__).resolve().parents[3] / "tools" / "hw.py")
hw = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hw)

import numpy as np

SHOTS = 4096
impl = hw.sibling(__file__, "qiskit_impl")
CASES = {"zero": (0.0, 0.0), "one": (np.pi, 0.0), "plus": (np.pi / 2, 0.0), "generic": (1.0, 0.5),
         "generic2": (2.2, -1.3)}


def circuits() -> dict:
    return {name: impl.build_circuit(theta, phi) for name, (theta, phi) in CASES.items()}


def analyse(run: dict) -> dict:
    out = {}
    for name in CASES:
        c = hw.counts(run, name)
        alice = hw.probs(hw.marginal(c, [0, 1]))
        out[name] = {"P(Bob reads 0)": hw.prob(hw.marginal(c, [2]), "0"),
                     "Alice m0m1 max deviation from 1/4": max(abs(alice.get(k, 0.0) - 0.25) for k in ("00", "01", "10", "11"))}
    return out


if __name__ == "__main__":
    hw.show(__file__, analyse)

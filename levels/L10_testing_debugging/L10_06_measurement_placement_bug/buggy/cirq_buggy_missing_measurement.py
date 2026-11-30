"""L10-06 BUGGY (cirq): missing_measurement.

Only q0 is measured at the end. The bit for q1 is never written and reads as 0, so Phi+ and Phi- (q1 = 0 after
decoding) still come out right, and every run is still deterministic; Psi+ and Psi- are read with q1 = 0.
"""
import importlib.util
from collections import Counter
from pathlib import Path

import cirq

_spec = importlib.util.spec_from_file_location("l10_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
MEASURED = (0,)                                                    # BUG: q1 is never measured
Q = cirq.LineQubit.range(2)
ONE = {"h": cirq.H, "x": cirq.X}


def build_circuit(bell="psi_minus", extra=False) -> cirq.Circuit:
    ops = [cirq.CNOT(Q[o[1]], Q[o[2]]) if o[0] == "cx" else ONE[o[0]](Q[o[1]]) for o in common.BELL[bell]]
    if extra:
        ops.append(cirq.measure(*Q, key="mid"))                   # mid-circuit: collapses the Bell state
    ops += [cirq.CNOT(Q[0], Q[1]), cirq.H(Q[0]), cirq.measure(*(Q[q] for q in MEASURED), key="m")]
    return cirq.Circuit(ops)


def counts(bell, extra=False, shots=common.SHOTS, seed=common.SEED) -> dict:
    bits = cirq.Simulator(seed=seed).run(build_circuit(bell, extra), repetitions=shots).measurements["m"]
    return {common.pad(k): v for k, v in Counter("".join(str(b) for b in row) for row in bits).items()}

"""L10-06 BUGGY (pennylane): missing_measurement.

Only q0 is measured at the end. The bit for q1 is never written and reads as 0, so Phi+ and Phi- (q1 = 0 after
decoding) still come out right, and every run is still deterministic; Psi+ and Psi- are read with q1 = 0.
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l10_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
MEASURED = (0,)                                                    # BUG: q1 is never measured
ONE = {"h": qml.Hadamard, "x": qml.PauliX}


def counts(bell, extra=False, shots=common.SHOTS, seed=common.SEED) -> dict:
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", seed=seed), mcm_method="one-shot")
    def run():
        for op in common.BELL[bell]:
            if op[0] == "cx":
                qml.CNOT(wires=[op[1], op[2]])
            else:
                ONE[op[0]](wires=op[1])
        if extra:
            qml.measure(0)                                       # mid-circuit: collapses the Bell state
            qml.measure(1)
        qml.CNOT(wires=[0, 1])
        qml.Hadamard(wires=0)
        return qml.counts(wires=list(MEASURED))
    return {common.pad(str(k)): int(v) for k, v in run().items()}

"""L10-06 Missing/extra measurement bug (PennyLane).

Bell-basis measurement on a seeded default.qubit device; the extra mid-circuit measurement uses qml.measure
(mcm_method="one-shot"), the final readout qml.counts on the wires in MEASURED (wire 0 first).
"""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l10_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
MEASURED = (0, 1)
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


if __name__ == "__main__":
    for b in common.BELL:
        print(f"{b:<10} expected {common.EXPECTED[b]}  got {dict(sorted(counts(b).items()))}   "
              f"with extra measurement {dict(sorted(counts(b, extra=True).items()))}")

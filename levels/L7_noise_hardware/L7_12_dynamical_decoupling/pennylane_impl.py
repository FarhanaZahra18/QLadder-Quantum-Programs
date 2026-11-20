"""L7-12 Dynamical decoupling (PennyLane). Same circuit, noise and averaging as qiskit_impl.py."""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_12_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
dev = qml.device("default.qubit", wires=2)
PULSED = (0, 1)


@qml.qnode(dev)
def _idle(t, d0, d1, dd):
    qml.Hadamard(wires=0)
    qml.CNOT(wires=[0, 1])
    segs = common.segments(t, dd)
    for k, s in enumerate(segs):
        qml.RZ(d0 * s, wires=0)
        qml.RZ(d1 * s, wires=1)
        if k < len(segs) - 1:
            for q in PULSED:
                qml.PauliX(wires=q)
    qml.CNOT(wires=[0, 1])
    qml.Hadamard(wires=0)
    return qml.probs(wires=[0, 1])


def fidelity(t, d0, d1, dd) -> float:
    return float(_idle(t, d0, d1, dd)[0])


def curves() -> dict:
    return {dd: {t: common.average(fidelity, t, dd) for t in common.TIMES} for dd in (False, True)}


if __name__ == "__main__":
    c = curves()
    for t in common.TIMES:
        print(f"t = {t:4.0f} us: no DD {c[False][t]:.4f} (model {common.model_free(t):.4f}) | DD {c[True][t]:.4f}")

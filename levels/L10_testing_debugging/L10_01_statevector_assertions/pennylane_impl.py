"""L10-01 Statevector assertions (PennyLane).

Same assertion helpers as qiskit_impl.py. Exact states from qml.state on default.qubit; sampled counts from
qml.counts with a seeded device (a new device per seed, so each seed is reproducible) and qml.set_shots.
"""
import importlib.util
from pathlib import Path

import numpy as np
import pennylane as qml

_spec = importlib.util.spec_from_file_location("l10_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
GATES = {"x": qml.PauliX, "z": qml.PauliZ}


# --- the assertions -----------------------------------------------------------------------------------
def states_equal(actual, expected, atol=1e-9) -> bool:
    """Equal up to a global phase."""
    return bool(abs(abs(np.vdot(expected, actual)) - 1) < atol and abs(np.vdot(actual, actual) - 1) < atol)


def probabilities_equal(actual: dict, expected: dict, atol=1e-9) -> bool:
    return all(abs(actual.get(o, 0) - expected.get(o, 0)) < atol for o in common.OUTCOMES)


def counts_consistent(counts: dict, expected: dict, shots: int) -> bool:
    """Every outcome within Z_LIMIT standard deviations; impossible outcomes must not appear."""
    for o in common.OUTCOMES:
        p, c = expected.get(o, 0.0), counts.get(o, 0)
        if p == 0:
            if c:
                return False
            continue
        if abs(c - shots * p) > common.Z_LIMIT * np.sqrt(shots * p * (1 - p)):
            return False
    return True


# --- the program under test ---------------------------------------------------------------------------
def _program(variant):
    for op in common.VARIANTS[variant]:
        if op[0] == "ry":
            qml.RY(op[1], wires=op[2])
        elif op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        else:
            GATES[op[0]](wires=op[1])


@qml.qnode(qml.device("default.qubit", wires=2))
def _state(variant):
    _program(variant)
    return qml.state()


def state(variant) -> np.ndarray:
    return np.asarray(_state(variant))                             # wire 0 is the leftmost bit


def counts(variant, shots=common.SHOTS, seed=0) -> dict:
    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=2, seed=seed))
    def run():
        _program(variant)
        return qml.counts(wires=[0, 1])
    return {str(k): int(v) for k, v in run().items()}


if __name__ == "__main__":
    expected = common.EXPECTED_STATE["correct"]
    exp_p = common.probabilities(expected)
    for v in ("correct", "global_phase", "relative_phase", "missing_cx"):
        print(f"{v:<15} state ok {states_equal(state(v), expected)!s:<5}  counts ok {counts_consistent(counts(v), exp_p, common.SHOTS)}")

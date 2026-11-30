"""L10-01 Statevector assertions (Cirq).

Same assertion helpers as qiskit_impl.py. Exact states from cirq.Simulator; sampled counts from
cirq.Simulator(seed=...).run with a measurement on both qubits (q0 first in the key).
"""
import importlib.util
from collections import Counter
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l10_01_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(2)
GATES = {"x": cirq.X, "z": cirq.Z}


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
def build_circuit(variant="correct") -> cirq.Circuit:
    ops = []
    for op in common.VARIANTS[variant]:
        if op[0] == "ry":
            ops.append(cirq.ry(op[1]).on(Q[op[2]]))
        elif op[0] == "cx":
            ops.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
        else:
            ops.append(GATES[op[0]](Q[op[1]]))
    return cirq.Circuit(ops)


def state(variant) -> np.ndarray:
    return cirq.Simulator(dtype=np.complex128).simulate(build_circuit(variant), qubit_order=Q).final_state_vector


def counts(variant, shots=common.SHOTS, seed=0) -> dict:
    c = build_circuit(variant) + cirq.measure(*Q, key="m")
    bits = cirq.Simulator(seed=seed).run(c, repetitions=shots).measurements["m"]
    return dict(Counter("".join(str(b) for b in row) for row in bits))


if __name__ == "__main__":
    expected = common.EXPECTED_STATE["correct"]
    exp_p = common.probabilities(expected)
    for v in ("correct", "global_phase", "relative_phase", "missing_cx"):
        print(f"{v:<15} state ok {states_equal(state(v), expected)!s:<5}  counts ok {counts_consistent(counts(v), exp_p, common.SHOTS)}")

"""L7-06 BUGGY (cirq): coupling_map_ignored.

The compiler is only told the native gate set, not which qubits are connected. The result uses only
native gates and does exactly the right thing in simulation, but it puts two-qubit gates on q0 and q2,
which are not connected on the device, so it could not run there.
"""
import importlib.util
from pathlib import Path

import cirq
import networkx as nx
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_06_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(3)
GATESET = cirq.CZTargetGateset()
DEVICE_GRAPH = nx.Graph([(Q[a], Q[b]) for a, b in common.COUPLING])


def program() -> cirq.Circuit:
    return cirq.Circuit([cirq.H(Q[0]), cirq.TOFFOLI(Q[0], Q[1], Q[2]), cirq.CNOT(Q[0], Q[2]), cirq.ry(0.7).on(Q[1])])


def compile_program():
    """Returns (compiled circuit, initial mapping, final mapping)."""
    native = cirq.optimize_for_target_gateset(program(), gateset=GATESET)
    routed, initial, final = native, {q: q for q in Q}, {q: q for q in Q}      # BUG: coupling map ignored (no routing)
    return cirq.optimize_for_target_gateset(routed, gateset=GATESET), initial, final


def equivalent(compiled, initial, final) -> bool:
    try:
        cirq.testing.assert_circuits_have_same_unitary_given_final_permutation(
            compiled, program().transform_qubits(initial), qubit_map=final)
        return True
    except AssertionError:
        return False


def report(result) -> dict:
    compiled, initial, final = result
    ops = list(compiled.all_operations())
    pairs = [tuple(q.x for q in op.qubits) for op in ops if len(op.qubits) == 2]
    return {"gates": {type(op.gate).__name__ for op in ops}, "two_qubit_pairs": pairs,
            "equivalent": equivalent(compiled, initial, final), "two_qubit_count": len(pairs)}


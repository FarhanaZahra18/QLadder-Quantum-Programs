"""L7-06 Transpile to native gates (Cirq). Same program as qiskit_impl.py.
    1. cirq.optimize_for_target_gateset(..., CZTargetGateset())  -> PhasedXZ + CZ
    2. cirq.RouteCQC(line graph).route_circuit                 -> SWAPs so every CZ is on a coupled pair
    3. optimise for the gate set again                         -> SWAPs become CZ + PhasedXZ
Equivalence is checked with the initial placement and final permutation that routing reports.
"""
import importlib.util
from pathlib import Path

import cirq
import networkx as nx
import numpy as np

_spec = importlib.util.spec_from_file_location("l7_06_common", Path(__file__).parent / "common.py")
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
    routed, initial, final = cirq.RouteCQC(DEVICE_GRAPH).route_circuit(native)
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


if __name__ == "__main__":
    print(program())
    r = report(compile_program())
    print("compiled gates:", sorted(r["gates"]), "| two-qubit gates:", r["two_qubit_count"])
    print("only native gates:", r["gates"] <= common.NATIVE["cirq"])
    print("two-qubit gates on pairs:", sorted(set(r["two_qubit_pairs"])), "| all coupled:", common.coupled(r["two_qubit_pairs"]))
    print("same operation as the program (permutation undone):", r["equivalent"])

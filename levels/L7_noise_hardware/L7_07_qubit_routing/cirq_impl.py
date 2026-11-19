"""L7-07 Qubit mapping and routing (Cirq). Same router and checks as qiskit_impl.py."""
import importlib.util
from pathlib import Path

import cirq

_spec = importlib.util.spec_from_file_location("l7_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)


def to_circuit(ops) -> cirq.Circuit:
    gates = []
    for op in ops:
        if op[0] == "h":
            gates.append(cirq.H(Q[op[1]]))
        elif op[0] == "ry":
            gates.append(cirq.ry(op[1]).on(Q[op[2]]))
        elif op[0] == "cx":
            gates.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
        else:
            gates.append(cirq.SWAP(Q[op[1]], Q[op[2]]))
    return cirq.Circuit(gates)


def unitary(ops):
    return to_circuit(ops).unitary(qubit_order=Q)                        # q0-first


def report(route=common.route) -> dict:
    routed, layout = route()
    expected = common.layout_matrix(layout) @ unitary(common.PROGRAM)
    return {"routed": routed, "layout": layout, "swaps": sum(op[0] == "swap" for op in routed),
            "pairs": common.two_qubit_pairs(routed), "cx_pairs": common.two_qubit_pairs(routed, ("cx",)),
            "equivalent": common.same_up_to_phase(expected, unitary(routed))}


if __name__ == "__main__":
    r = report()
    print(to_circuit(r["routed"]))
    print("SWAPs inserted:", r["swaps"], "| final layout (logical -> physical):", r["layout"])
    print("all two-qubit gates (CNOTs and SWAPs) on neighbours:", common.coupled(r["pairs"]))
    print("routed = layout permutation x program:", r["equivalent"])

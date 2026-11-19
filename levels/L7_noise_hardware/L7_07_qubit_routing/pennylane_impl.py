"""L7-07 Qubit mapping and routing (PennyLane). Same router and checks as qiskit_impl.py."""
import importlib.util
from pathlib import Path

import pennylane as qml

_spec = importlib.util.spec_from_file_location("l7_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
WIRES = list(range(common.N))


def apply(ops):
    for op in ops:
        if op[0] == "h":
            qml.Hadamard(wires=op[1])
        elif op[0] == "ry":
            qml.RY(op[1], wires=op[2])
        elif op[0] == "cx":
            qml.CNOT(wires=[op[1], op[2]])
        else:
            qml.SWAP(wires=[op[1], op[2]])


def unitary(ops):
    return qml.matrix(apply, wire_order=WIRES)(ops)                  # q0-first


def report(route=common.route) -> dict:
    routed, layout = route()
    expected = common.layout_matrix(layout) @ unitary(common.PROGRAM)
    return {"routed": routed, "layout": layout, "swaps": sum(op[0] == "swap" for op in routed),
            "pairs": common.two_qubit_pairs(routed), "cx_pairs": common.two_qubit_pairs(routed, ("cx",)),
            "equivalent": common.same_up_to_phase(expected, unitary(routed))}


if __name__ == "__main__":
    r = report()
    print(qml.draw(apply, wire_order=WIRES)(r["routed"]))
    print("SWAPs inserted:", r["swaps"], "| final layout (logical -> physical):", r["layout"])
    print("all two-qubit gates (CNOTs and SWAPs) on neighbours:", common.coupled(r["pairs"]))
    print("routed = layout permutation x program:", r["equivalent"])

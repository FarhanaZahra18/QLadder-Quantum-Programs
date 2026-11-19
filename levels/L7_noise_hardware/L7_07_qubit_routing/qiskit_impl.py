"""L7-07 Qubit mapping and routing (Qiskit). Device 0 - 1 - 2 - 3.

common.route() inserts SWAPs so every CNOT acts on neighbours. The routed circuit equals the program
followed by moving each logical qubit to its final physical qubit: U_routed = P_final @ U_program.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l7_07_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def to_circuit(ops) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    for op in ops:
        if op[0] == "h":
            qc.h(op[1])
        elif op[0] == "ry":
            qc.ry(op[1], op[2])
        elif op[0] == "cx":
            qc.cx(op[1], op[2])
        else:
            qc.swap(op[1], op[2])
    return qc


def build_circuit() -> QuantumCircuit:
    return to_circuit(common.PROGRAM)


def unitary(ops):
    return Operator(to_circuit(ops)).reverse_qargs().data          # q0-first


def report(route=common.route) -> dict:
    routed, layout = route()
    expected = common.layout_matrix(layout) @ unitary(common.PROGRAM)
    return {"routed": routed, "layout": layout, "swaps": sum(op[0] == "swap" for op in routed),
            "pairs": common.two_qubit_pairs(routed), "cx_pairs": common.two_qubit_pairs(routed, ("cx",)),
            "equivalent": common.same_up_to_phase(expected, unitary(routed))}


if __name__ == "__main__":
    print(build_circuit().draw())
    r = report()
    print(to_circuit(r["routed"]).draw())
    print("SWAPs inserted:", r["swaps"], "| final layout (logical -> physical):", r["layout"])
    print("all two-qubit gates (CNOTs and SWAPs) on neighbours:", common.coupled(r["pairs"]))
    print("routed = layout permutation x program:", r["equivalent"])

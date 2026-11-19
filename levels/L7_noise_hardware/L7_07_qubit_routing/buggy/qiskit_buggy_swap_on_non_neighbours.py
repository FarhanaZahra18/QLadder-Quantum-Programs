"""L7-07 BUGGY (qiskit): swap_on_non_neighbours.

The router (copied from common.py) moves the control qubit with one SWAP straight to the qubit next to
the target, instead of one step at a time. That SWAP acts on qubits that are not connected. Every CNOT
is still on neighbours and the circuit is still correct in simulation.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l7_07_common", Path(__file__).parent.parent / "common.py")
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


def route(program=common.PROGRAM):
    """Return (routed ops on physical qubits, final layout). layout[l] = physical qubit holding logical l."""
    layout = list(range(common.N))
    out = []
    for op in program:
        if op[0] == "cx":
            c, t = op[1], op[2]
            path = common.shortest_path(layout[c], layout[t])
            for a, b in [(path[0], path[-2])] if len(path) > 2 else []:   # BUG: one SWAP jumps straight next to the target
                out.append(("swap", a, b))
                la, lb = layout.index(a), layout.index(b)
                layout[la], layout[lb] = b, a
            out.append(("cx", layout[c], layout[t]))
        elif op[0] == "h":
            out.append(("h", layout[op[1]]))
        else:
            out.append(("ry", op[1], layout[op[2]]))
    return out, layout



def report(route=route) -> dict:
    routed, layout = route()
    expected = common.layout_matrix(layout) @ unitary(common.PROGRAM)
    return {"routed": routed, "layout": layout, "swaps": sum(op[0] == "swap" for op in routed),
            "pairs": common.two_qubit_pairs(routed), "cx_pairs": common.two_qubit_pairs(routed, ("cx",)),
            "equivalent": common.same_up_to_phase(expected, unitary(routed))}


"""L7-08 BUGGY (cirq): width_counted_as_depth.

The metrics report the number of qubits as the depth. On a GHZ circuit (depth 3 on 3 qubits) the
number is right by coincidence, and "depth does not grow after optimisation" still holds.
"""
import importlib.util
from pathlib import Path

import cirq

_spec = importlib.util.spec_from_file_location("l7_08_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)


def to_circuit(ops) -> cirq.Circuit:
    gates = []
    for op in ops:
        if op[0] == "h":
            gates.append(cirq.H(Q[op[1]]))
        elif op[0] == "x":
            gates.append(cirq.X(Q[op[1]]))
        elif op[0] == "rz":
            gates.append(cirq.rz(op[1]).on(Q[op[2]]))
        elif op[0] == "ry":
            gates.append(cirq.ry(op[1]).on(Q[op[2]]))
        else:
            gates.append(cirq.CNOT(Q[op[1]], Q[op[2]]))
    return cirq.Circuit(gates)                                    # EARLIEST insertion packs the moments


def optimise(c: cirq.Circuit) -> cirq.Circuit:
    out = cirq.optimize_for_target_gateset(c, gateset=cirq.CZTargetGateset())
    out = cirq.drop_negligible_operations(out)
    return cirq.Circuit(out.all_operations())                     # repack


def metrics(c: cirq.Circuit) -> dict:
    return {"depth": len(c.all_qubits()), "width": len(c.all_qubits()), "size": len(list(c.all_operations()))}   # BUG: width reported as depth


def report(ops=common.PROGRAM) -> dict:
    before = to_circuit(ops)
    after = optimise(before)
    return {"before": metrics(before), "after": metrics(after),
            "equivalent": cirq.equal_up_to_global_phase(cirq.unitary(before), cirq.unitary(after), atol=1e-8)}


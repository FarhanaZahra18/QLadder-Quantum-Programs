"""L7-08 Circuit depth and optimisation (Cirq).

Cirq has no plain "cancel inverses" pass, so optimize_for_target_gateset(CZTargetGateset) merges
neighbouring gates and rewrites them as PhasedXZ and CZ, which also removes the redundant pairs.
Depth is the number of moments after packing every gate as early as possible.
"""
import importlib.util
from pathlib import Path

import cirq

_spec = importlib.util.spec_from_file_location("l7_08_common", Path(__file__).parent / "common.py")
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
    return {"depth": len(c), "width": len(c.all_qubits()), "size": len(list(c.all_operations()))}


def report(ops=common.PROGRAM) -> dict:
    before = to_circuit(ops)
    after = optimise(before)
    return {"before": metrics(before), "after": metrics(after),
            "equivalent": cirq.equal_up_to_global_phase(cirq.unitary(before), cirq.unitary(after), atol=1e-8)}


if __name__ == "__main__":
    print(to_circuit(common.PROGRAM))
    print(optimise(to_circuit(common.PROGRAM)))
    r = report()
    print("before:", r["before"])
    print("after: ", r["after"])
    print("same unitary:", r["equivalent"])

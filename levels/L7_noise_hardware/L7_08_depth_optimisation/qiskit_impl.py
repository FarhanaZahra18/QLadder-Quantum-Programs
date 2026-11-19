"""L7-08 Circuit depth and optimisation (Qiskit).

Two transpiler passes remove redundancy: InverseCancellation (H H, X X, CNOT CNOT) and
CommutativeCancellation (merges RZ(0.3) RZ(0.5) into RZ(0.8)). Depth, width and size are measured
before and after, and the optimised circuit must have the same unitary.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.circuit.library import CXGate, HGate, XGate
from qiskit.quantum_info import Operator
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import CommutativeCancellation, InverseCancellation

_spec = importlib.util.spec_from_file_location("l7_08_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def to_circuit(ops) -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    for op in ops:
        getattr(qc, op[0])(*op[1:])
    return qc


def build_circuit() -> QuantumCircuit:
    return to_circuit(common.PROGRAM)


def optimise(qc: QuantumCircuit) -> QuantumCircuit:
    return PassManager([InverseCancellation([HGate(), XGate(), CXGate()]), CommutativeCancellation()]).run(qc)


def metrics(qc: QuantumCircuit) -> dict:
    return {"depth": qc.depth(), "width": qc.num_qubits, "size": qc.size()}


def report(ops=common.PROGRAM) -> dict:
    before = to_circuit(ops)
    after = optimise(before)
    return {"before": metrics(before), "after": metrics(after),
            "equivalent": Operator(after).equiv(Operator(before))}


if __name__ == "__main__":
    print(build_circuit().draw())
    print(optimise(build_circuit()).draw())
    r = report()
    print("before:", r["before"])
    print("after: ", r["after"])
    print("same unitary:", r["equivalent"])

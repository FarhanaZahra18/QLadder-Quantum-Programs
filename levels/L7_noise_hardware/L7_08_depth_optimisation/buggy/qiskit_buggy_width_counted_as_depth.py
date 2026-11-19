"""L7-08 BUGGY (qiskit): width_counted_as_depth.

The metrics report the number of qubits as the depth. On a GHZ circuit (depth 3 on 3 qubits) the
number is right by coincidence, and "depth does not grow after optimisation" still holds.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.circuit.library import CXGate, HGate, XGate
from qiskit.quantum_info import Operator
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import CommutativeCancellation, InverseCancellation

_spec = importlib.util.spec_from_file_location("l7_08_common", Path(__file__).parent.parent / "common.py")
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
    return {"depth": qc.num_qubits, "width": qc.num_qubits, "size": qc.size()}     # BUG: width reported as depth


def report(ops=common.PROGRAM) -> dict:
    before = to_circuit(ops)
    after = optimise(before)
    return {"before": metrics(before), "after": metrics(after),
            "equivalent": Operator(after).equiv(Operator(before))}


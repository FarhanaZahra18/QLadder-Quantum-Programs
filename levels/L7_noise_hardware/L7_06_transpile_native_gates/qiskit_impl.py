"""L7-06 Transpile to native gates (Qiskit).

transpile() rewrites the program for a target: decompose into the basis gates rz, sx, x, cx, and
route two-qubit gates onto the coupling map 0 - 1 - 2 (inserting SWAPs, then decomposing them too).
Operator.from_circuit() undoes the final qubit layout, so equivalence can be checked directly.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l7_06_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
BASIS = sorted(common.NATIVE["qiskit"])
COUPLING_MAP = [list(e) for e in common.COUPLING] + [list(e)[::-1] for e in common.COUPLING]


def program() -> QuantumCircuit:
    qc = QuantumCircuit(3)
    qc.h(0)
    qc.ccx(0, 1, 2)
    qc.cx(0, 2)
    qc.ry(0.7, 1)
    return qc


def build_circuit() -> QuantumCircuit:
    return program()


def compile_program() -> QuantumCircuit:
    return transpile(program(), basis_gates=BASIS, coupling_map=COUPLING_MAP, optimization_level=1, seed_transpiler=7)


def report(compiled: QuantumCircuit) -> dict:
    pairs = [tuple(compiled.find_bit(q).index for q in inst.qubits) for inst in compiled.data if inst.operation.num_qubits == 2]
    return {"gates": set(compiled.count_ops()), "two_qubit_pairs": pairs,
            "equivalent": Operator.from_circuit(compiled).equiv(Operator(program())),
            "two_qubit_count": len(pairs), "depth": compiled.depth()}


if __name__ == "__main__":
    print(program().draw())
    compiled = compile_program()
    r = report(compiled)
    print("compiled gate counts:", dict(compiled.count_ops()), "| depth", r["depth"])
    print("only native gates:", r["gates"] <= common.NATIVE["qiskit"])
    print("two-qubit gates on pairs:", sorted(set(r["two_qubit_pairs"])), "| all coupled:", common.coupled(r["two_qubit_pairs"]))
    print("same operation as the program (layout undone):", r["equivalent"])

"""L7-06 BUGGY (qiskit): coupling_map_ignored.

The compiler is only told the native gate set, not which qubits are connected. The result uses only
native gates and does exactly the right thing in simulation, but it puts two-qubit gates on q0 and q2,
which are not connected on the device, so it could not run there.
"""
import importlib.util
from pathlib import Path

from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Operator

_spec = importlib.util.spec_from_file_location("l7_06_common", Path(__file__).parent.parent / "common.py")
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
    return transpile(program(), basis_gates=BASIS, optimization_level=1, seed_transpiler=7)   # BUG: coupling map ignored


def report(compiled: QuantumCircuit) -> dict:
    pairs = [tuple(compiled.find_bit(q).index for q in inst.qubits) for inst in compiled.data if inst.operation.num_qubits == 2]
    return {"gates": set(compiled.count_ops()), "two_qubit_pairs": pairs,
            "equivalent": Operator.from_circuit(compiled).equiv(Operator(program())),
            "two_qubit_count": len(pairs), "depth": compiled.depth()}


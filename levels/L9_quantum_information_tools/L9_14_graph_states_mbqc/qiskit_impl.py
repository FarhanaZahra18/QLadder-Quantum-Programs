"""L9-14 Graph states and MBQC (Qiskit).

Graph states from H and CZ, checked with their stabilizers. MBQC on a 4-qubit cluster chain: one Statevector run
per outcome branch (the adapted angles depend on earlier outcomes), projection onto the outcomes, then the
Pauli corrections on the output qubit.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import SparsePauliOp, Statevector

_spec = importlib.util.spec_from_file_location("l9_14_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def graph_circuit(edges, n=common.N) -> QuantumCircuit:
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for a, b in edges:
        qc.cz(a, b)
    return qc


def stabilizer_values(name) -> list:
    sv = Statevector(graph_circuit(common.GRAPHS[name]))
    return [float(sv.expectation_value(SparsePauliOp(l[::-1])).real) for l in common.stabilizer_labels(common.GRAPHS[name])]


def graph_state(name) -> np.ndarray:
    return Statevector(graph_circuit(common.GRAPHS[name]).reverse_bits()).data


def adapted_angles(angles, branch):
    t1, t2, t3 = angles
    m1, m2, _ = branch
    return t1, (-1) ** m1 * t2, (-1) ** m2 * t3


def build_circuit(angles=common.ANGLE_SETS[0], branch=(0, 0, 0), inp="generic") -> QuantumCircuit:
    qc = QuantumCircuit(common.N)
    for op in common.INPUTS[inp]:
        getattr(qc, op[0])(*op[1:], 0)
    qc.h([1, 2, 3])
    for q in range(common.N - 1):
        qc.cz(q, q + 1)
    for q, t in enumerate(adapted_angles(angles, branch)):
        qc.rz(t, q)                                               # measure q in the theta basis:
        qc.h(q)                                                   # RZ(theta), H, then Z
    return qc


def correct(out, branch):
    m1, m2, m3 = branch
    x, z = np.array([[0, 1], [1, 0]]), np.diag([1, -1])
    if m2:
        out = z @ out
    if m1 ^ m3:
        out = x @ out
    return out


def run_branch(angles, branch, inp):
    """(probability of this branch, corrected output state of q3)."""
    psi = Statevector(build_circuit(angles, branch, inp).reverse_bits()).data
    p, out = common.branch_output(psi, branch)
    return p, correct(out, branch)


def mbqc_fidelities(angles, inp) -> dict:
    target = common.target_unitary(angles) @ common.input_vector(inp)
    return {b: common.state_fidelity(run_branch(angles, b, inp)[1], target) for b in common.BRANCHES}


if __name__ == "__main__":
    print(build_circuit().draw())
    for name, edges in common.GRAPHS.items():
        print(f"{name:<5} graph: stabilizers {common.stabilizer_labels(edges)} all +1: {np.allclose(stabilizer_values(name), 1)}")
    for angles in common.ANGLE_SETS:
        probs = [run_branch(angles, b, "generic")[0] for b in common.BRANCHES]
        f = mbqc_fidelities(angles, "generic")
        print(f"angles {np.round(angles, 3)}: branch probabilities {np.round(probs, 4)}, "
              f"worst fidelity with H RZ H RZ H RZ |psi> {min(f.values()):.6f}")

"""L9-10 Clifford / stabilizer simulation (Cirq).

Same hand-written tableau as qiskit_impl.py, checked against cirq.CliffordTableau (via
cirq.CliffordTableauSimulationState and cirq.act_on) and against a full state vector.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l9_10_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
Q = cirq.LineQubit.range(common.N)
GATES = {"h": cirq.H, "s": cirq.S}


def tableau(ops, n=common.N):
    """Stabilizer rows (x, z, r) of the state C|0...0>; row i starts as Z_i."""
    x, z, r = np.zeros((n, n), bool), np.eye(n, dtype=bool), np.zeros(n, bool)
    for op in ops:
        if op[0] == "h":
            q = op[1]
            r ^= x[:, q] & z[:, q]
            x[:, q], z[:, q] = z[:, q].copy(), x[:, q].copy()
        elif op[0] == "s":
            q = op[1]
            r ^= x[:, q] & z[:, q]
            z[:, q] ^= x[:, q]
        else:
            a, b = op[1], op[2]
            r ^= x[:, a] & z[:, b] & ~(x[:, b] ^ z[:, a])
            x[:, b] ^= x[:, a]
            z[:, a] ^= z[:, b]
    return x, z, r


def stabilizers(ops, n=common.N) -> list:
    x, z, r = tableau(ops, n)
    return [common.to_label(x[i], z[i], r[i]) for i in range(n)]


def _ops(ops, qubits=Q):
    return [cirq.CNOT(qubits[o[1]], qubits[o[2]]) if o[0] == "cx" else GATES[o[0]](qubits[o[1]]) for o in ops]


def build_circuit(ops=None) -> cirq.Circuit:
    return cirq.Circuit(_ops(common.CIRCUITS["random"] if ops is None else ops))


def library_stabilizers(ops) -> list:
    state = cirq.CliffordTableauSimulationState(cirq.CliffordTableau(common.N), qubits=Q)
    for op in _ops(ops):
        cirq.act_on(op, state)
    out = []
    for d in state.tableau.stabilizers():
        chars = "".join("IXYZ"[int(v)] for v in d.pauli_mask)
        out.append(("+" if d.coefficient.real > 0 else "-") + chars)
    return out


def statevector(ops) -> np.ndarray:
    return cirq.Simulator(dtype=np.complex128).simulate(build_circuit(ops), qubit_order=Q).final_state_vector


if __name__ == "__main__":
    for name, ops in common.CIRCUITS.items():
        same = common.canonical(stabilizers(ops)) == common.canonical(library_stabilizers(ops))
        print(f"{name:<9} same group as cirq.CliffordTableau: {same}")

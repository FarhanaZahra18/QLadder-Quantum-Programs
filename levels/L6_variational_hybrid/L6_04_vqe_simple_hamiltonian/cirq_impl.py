"""L6-04 VQE for a simple Hamiltonian (Cirq). Same ansatz, energy and parameter-shift gradient descent
as qiskit_impl.py; energies from simulate_expectation_values with a cirq.PauliSum.
"""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l6_04_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
ENTANGLERS = [(0, 1)]
Q = cirq.LineQubit.range(2)
SIM = cirq.Simulator(dtype=np.complex128)
_OPS = {"X": cirq.X, "Y": cirq.Y, "Z": cirq.Z}


def ansatz(t) -> cirq.Circuit:
    ops = [cirq.ry(t[0]).on(Q[0]), cirq.ry(t[1]).on(Q[1])]
    ops += [cirq.CNOT(Q[c], Q[tgt]) for c, tgt in ENTANGLERS]
    ops += [cirq.ry(t[2]).on(Q[0]), cirq.ry(t[3]).on(Q[1])]
    return cirq.Circuit(ops)


def energy_fn(terms=common.HEISENBERG):
    H = cirq.PauliSum()
    for c, label in terms:
        H += cirq.PauliString({Q[k]: _OPS[ch] for k, ch in enumerate(label) if ch != "I"}, coefficient=c)
    return lambda t: float(np.real(SIM.simulate_expectation_values(ansatz(t), observables=[H])[0]))


def state(t) -> np.ndarray:
    return SIM.simulate(ansatz(t), qubit_order=Q).final_state_vector


def run_vqe(terms=common.HEISENBERG):
    return common.vqe(energy_fn(terms))


if __name__ == "__main__":
    print(ansatz(common.START))
    for name, terms in (("Heisenberg XX+YY+ZZ", common.HEISENBERG), ("product Z0+Z1+0.5X0", common.PRODUCT)):
        t, h = run_vqe(terms)
        fid = abs(np.vdot(common.ground_state(terms), state(t))) ** 2
        print(f"{name}: E after steps 0/10/50/100 = " + ", ".join(f"{h[i]:+.4f}" for i in (0, 10, 50, 100))
              + f" | exact E0 = {common.ground_energy(terms):+.4f} | fidelity {fid:.6f}")

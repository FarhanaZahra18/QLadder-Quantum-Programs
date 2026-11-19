"""L6-13 BUGGY (qiskit): generator_never_updated.

The generator step computes the new angles but returns the old ones. Training still runs without errors and
the discriminator keeps learning: it gets better and better at telling real from fake, which can look like
progress. But the generated distribution never changes.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_13_common", Path(__file__).parent.parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def generator(qc, t):
    qc.ry(t[0], 0)
    qc.ry(t[1], 1)
    qc.cx(0, 1)
    qc.ry(t[2], 0)
    qc.ry(t[3], 1)


def discriminator(qc, phi):
    for x, angle in zip(common.OUTCOMES, phi):
        qc.append(RYGate(angle).control(2, ctrl_state=x[::-1], annotated=True), [0, 1, 2])   # little-endian


def gen_probs(t) -> np.ndarray:
    qc = QuantumCircuit(2)
    generator(qc, t)
    return Statevector.from_instruction(qc).reverse_qargs().probabilities()


def d_values(phi) -> np.ndarray:
    """D(x) for all 4 outcomes from ONE circuit: H H puts every x in with weight 1/4, so P(x, q2 = 1) = D(x) / 4."""
    qc = QuantumCircuit(3)
    qc.h([0, 1])
    discriminator(qc, phi)
    p = Statevector.from_instruction(qc).reverse_qargs().probabilities().reshape(4, 2)
    return 4 * p[:, 1]


def gan_circuit(t, phi) -> QuantumCircuit:
    qc = QuantumCircuit(3)
    generator(qc, t)
    discriminator(qc, phi)
    return qc


def build_circuit():
    return gan_circuit(common.T0, common.PHI0)


def fake_score(t, phi) -> float:
    """P(q2 = 1) with the generator's output fed straight into the discriminator."""
    return float(Statevector.from_instruction(gan_circuit(t, phi)).probabilities([2])[1])


def generator_step(t, d):
    grad = common.shift_grad(gen_probs, t) @ np.log(d)
    new_t = t + common.LR_G * grad
    return t                       # BUG: returns the old angles, so the generator is never updated


def run():
    return common.train(gen_probs, d_values, generator_step)


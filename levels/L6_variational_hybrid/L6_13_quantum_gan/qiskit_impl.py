"""L6-13 Quantum GAN (Qiskit).

A 2-qubit generator learns to output the distribution [0.1, 0.4, 0.4, 0.1] over 00, 01, 10, 11.
A 1-qubit discriminator (q2), controlled on the generator's qubits, scores each outcome: D(x) = P(q2 = 1 | x).
They train against each other (common.train); at the end p_G matches the target and D(x) = 1/2.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate
from qiskit.quantum_info import Statevector

_spec = importlib.util.spec_from_file_location("l6_13_common", Path(__file__).parent / "common.py")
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
    return new_t


def run():
    return common.train(gen_probs, d_values, generator_step)


if __name__ == "__main__":
    print(build_circuit().draw(fold=-1))
    t, phi, hist = run()
    print("step | KL(real || generated) | real score - fake score")
    for i in (0, 10, 25, 50, 99):
        print(f"{i + 1:4} | {hist[i][0]:.5f}              | {hist[i][1]:+.5f}")
    print("target    :", common.P_REAL.tolist())
    print("generated :", np.round(gen_probs(t), 4).tolist())
    print("D(x)      :", np.round(d_values(phi), 4).tolist(), "(1/2 = cannot tell real from fake)")
    print(f"fake score from the 3-qubit circuit {fake_score(t, phi):.4f} = sum p_G(x) D(x) = "
          f"{np.dot(gen_probs(t), d_values(phi)):.4f}")

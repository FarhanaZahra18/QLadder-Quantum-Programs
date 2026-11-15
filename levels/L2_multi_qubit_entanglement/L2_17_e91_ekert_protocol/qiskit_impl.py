"""L2-17 E91 (Ekert) quantum key distribution (Qiskit).

Alice and Bob share Bell pairs |Phi+>. Each measures their half along a random angle:
    Alice: 0, pi/4, pi/2      Bob: pi/4, pi/2, 3pi/4       (angles in the X-Z plane; 0 = Z, pi/2 = X)
  * Rounds with the SAME angle give identical bits -> the secret key.
  * Rounds (a1/a3, b1/b3) give a CHSH value S. Entangled pairs: S = 2*sqrt(2) ~ 2.83.
    If Eve measures a qubit in transit, the entanglement breaks and |S| <= 2: Alice and Bob notice.
Measuring "along angle t" = RY(-t), then measure Z. Eve's mid-circuit measurement needs Qiskit Aer's SamplerV2.
"""
import importlib.util
from pathlib import Path

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister
from qiskit_aer.primitives import SamplerV2

_spec = importlib.util.spec_from_file_location("l2_17_common", Path(__file__).with_name("common.py"))
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)


def build_circuit(alice_angle: float = 0.0, bob_angle: float = np.pi / 4, eve: bool = False) -> QuantumCircuit:
    q = QuantumRegister(2, "q")
    eve_c, res = ClassicalRegister(1, "eve"), ClassicalRegister(2, "res")
    qc = QuantumCircuit(q, eve_c, res)
    qc.h(0)
    qc.cx(0, 1)                     # shared Bell pair |Phi+>: Alice q0, Bob q1
    if eve:
        qc.measure(1, eve_c[0])     # Eve measures Bob's qubit in Z on its way (breaks the entanglement)
    qc.ry(-alice_angle, 0)          # rotate each measurement direction onto Z
    qc.ry(-bob_angle, 1)
    qc.measure(0, res[0])
    qc.measure(1, res[1])
    return qc


def measure_batch(alice_angle, bob_angle, eve, shots, seed):
    data = SamplerV2(seed=seed).run([build_circuit(alice_angle, bob_angle, eve)], shots=shots).result()[0].data
    bits = data.res.get_bitstrings()           # "b a" (Qiskit: bit 0 on the right)
    return np.array([int(s[1]) for s in bits]), np.array([int(s[0]) for s in bits])


def run(n: int = 4000, eve: bool = False, seed: int = 11) -> dict:
    return common.run_e91(measure_batch, n, eve, seed)


if __name__ == "__main__":
    print(build_circuit().draw())
    for eve in (False, True):
        r = run(eve=eve)
        print(f"Eve {'ON ' if eve else 'OFF'}: S = {r['S']:.2f} (classical limit 2, quantum max 2.83)"
              f"   key {len(r['alice_key'])} bits, QBER = {r['qber']:.1%}")

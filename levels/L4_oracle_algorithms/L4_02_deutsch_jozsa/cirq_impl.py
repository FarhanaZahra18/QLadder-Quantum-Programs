"""L4-02 Deutsch-Jozsa (Cirq). Qubits 0..2 inputs, qubit 3 answer qubit."""
import importlib.util
from pathlib import Path

import cirq
import numpy as np

_spec = importlib.util.spec_from_file_location("l4_02_common", Path(__file__).parent / "common.py")
common = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(common)
N = common.N
Q = cirq.LineQubit.range(N + 1)
ANS = Q[N]


def oracle(name: str):
    if name == "const1":
        return [cirq.X(ANS)]
    if name.startswith("parity_"):
        return [cirq.CNOT(Q[i], ANS) for i, s in enumerate(name.split("_")[1]) if s == "1"]
    if name == "x0_xor_x1x2":
        return [cirq.CNOT(Q[0], ANS), cirq.TOFFOLI(Q[1], Q[2], ANS)]
    return []


def build_circuit(name: str = "x0_xor_x1x2") -> cirq.Circuit:
    return cirq.Circuit(cirq.X(ANS), cirq.H.on_each(*Q), *oracle(name),
                        cirq.H.on_each(*Q[:N]))          # final H layer on the inputs


def _sv(circuit):
    circuit = circuit + cirq.Circuit(cirq.I.on_each(*Q))
    return cirq.Simulator(dtype=np.complex128).simulate(circuit, qubit_order=Q).final_state_vector


def input_distribution(name: str) -> dict[str, float]:
    probs = np.abs(_sv(build_circuit(name))) ** 2
    marg = probs.reshape(2 ** N, 2).sum(axis=1)          # sum out the answer qubit (last bit)
    return {format(k, f"0{N}b"): round(float(p), 6) for k, p in enumerate(marg) if p > 1e-9}


def p_zero(name: str) -> float:
    return input_distribution(name).get("0" * N, 0.0)


def classify(name: str) -> str:
    return "constant" if p_zero(name) > 0.5 else "balanced"


def oracle_truth(name: str) -> dict[str, int]:
    out = {}
    for k in range(2 ** N):
        x = format(k, f"0{N}b")
        prep = [cirq.X(Q[i]) for i, b in enumerate(x) if b == "1"]
        out[x] = int(np.argmax(np.abs(_sv(cirq.Circuit(*prep, *oracle(name)))))) & 1
    return out


if __name__ == "__main__":
    print(build_circuit())
    print("f            | true type | P(000) | says     | input distribution")
    for name in common.FUNCTIONS:
        print(f"{name:12} | {common.kind(name):9} | {p_zero(name):6.2f} | {classify(name):8} | {input_distribution(name)}")

"""L4-03 BUGGY (cirq): secret_reversed.

The measured bits are read in the wrong order, so the secret comes out REVERSED.
Palindromic secrets (1, 101, 0110, 11011, 111) hide it.
"""
import cirq
import numpy as np


def oracle(secret: str, q):
    n = len(secret)
    return [cirq.CNOT(q[i], q[n]) for i, b in enumerate(secret) if b == "1"]


def build_circuit(secret: str = "1101") -> cirq.Circuit:
    n = len(secret)
    q = cirq.LineQubit.range(n + 1)
    return cirq.Circuit(cirq.X(q[n]), cirq.H.on_each(*q), *oracle(secret, q),
                        cirq.H.on_each(*q[:n]), cirq.measure(*q[:n], key="s"))


def counts(secret: str, shots: int = 100, seed: int = 42) -> dict[str, int]:
    rows = cirq.Simulator(seed=seed).run(build_circuit(secret), repetitions=shots).measurements["s"]
    out: dict[str, int] = {}
    for row in rows:
        key = "".join(str(int(b)) for b in row[::-1])   # BUG: bits reversed; Cirq is already qubit-0-first
        out[key] = out.get(key, 0) + 1
    return out


def recover(secret: str, shots: int = 100, seed: int = 42) -> str:
    c = counts(secret, shots, seed)
    return max(c, key=c.get)


def oracle_truth(secret: str) -> dict[str, int]:
    n = len(secret)
    q = cirq.LineQubit.range(n + 1)
    out = {}
    for k in range(2 ** n):
        x = format(k, f"0{n}b")
        prep = [cirq.X(q[i]) for i, b in enumerate(x) if b == "1"]
        circuit = cirq.Circuit(*prep, *oracle(secret, q), cirq.I.on_each(*q))
        sv = cirq.Simulator().simulate(circuit, qubit_order=q).final_state_vector
        out[x] = int(np.argmax(np.abs(sv))) & 1
    return out

"""L4-03 Bernstein-Vazirani (Cirq). Qubits 0..n-1 inputs, qubit n answer qubit.
cirq.measure(*inputs, key="s") stores bits in the order the qubits are listed: q0 first.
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
        key = "".join(str(int(b)) for b in row)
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


if __name__ == "__main__":
    print(build_circuit("1101"))
    print("secret | counts (100 shots) | recovered | queries: classical vs quantum")
    for s in ("1", "10", "110", "1101", "10011"):
        c = counts(s)
        print(f"{s:6} | {str(c):18} | {recover(s):9} | {len(s)} vs 1")

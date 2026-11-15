"""L4-03 Bernstein-Vazirani (PennyLane). Wires 0..n-1 inputs, wire n answer qubit.
qml.sample(wires=[0..n-1]) returns bits in wire order (qubit-0-first): no reversing needed.
"""
import numpy as np
import pennylane as qml


def oracle(secret: str):
    n = len(secret)
    for i, b in enumerate(secret):
        if b == "1":
            qml.CNOT(wires=[i, n])


def counts(secret: str, shots: int = 100, seed: int = 42) -> dict[str, int]:
    n = len(secret)

    @qml.set_shots(shots)
    @qml.qnode(qml.device("default.qubit", wires=n + 1, seed=seed))
    def circuit():
        qml.PauliX(wires=n)
        for w in range(n + 1):
            qml.Hadamard(wires=w)
        oracle(secret)
        for w in range(n):
            qml.Hadamard(wires=w)
        return qml.sample(wires=list(range(n)))

    rows = np.asarray(circuit()).astype(int).reshape(shots, n)
    out: dict[str, int] = {}
    for row in rows:
        key = "".join(str(b) for b in row)
        out[key] = out.get(key, 0) + 1
    return out


def recover(secret: str, shots: int = 100, seed: int = 42) -> str:
    c = counts(secret, shots, seed)
    return max(c, key=c.get)


def oracle_truth(secret: str) -> dict[str, int]:
    n = len(secret)
    dev = qml.device("default.qubit", wires=n + 1)

    @qml.qnode(dev)
    def node(bits):
        qml.BasisState(np.array(bits + [0]), wires=range(n + 1))
        oracle(secret)
        return qml.probs(wires=n)

    return {format(k, f"0{n}b"): int(round(float(node([int(c) for c in format(k, f"0{n}b")])[1])))
            for k in range(2 ** n)}


if __name__ == "__main__":
    print("secret | counts (100 shots) | recovered | queries: classical vs quantum")
    for s in ("1", "10", "110", "1101", "10011"):
        c = counts(s)
        print(f"{s:6} | {str(c):18} | {recover(s):9} | {len(s)} vs 1")

"""L5-03 QFT adder, Draper (PennyLane). Same layout and rotations as qiskit_impl.py.
QFT on b uses the built-in qml.QFT (q0-first) and qml.adjoint(qml.QFT); the addition is hand-built.
"""
import numpy as np
import pennylane as qml

N = 3
A = [0, 1, 2]
B = [3, 4, 5]
dev = qml.device("default.qubit", wires=2 * N)


def add_in_fourier_space():
    for i in range(N):
        weight = 2 ** (N - 1 - i)
        for j in range(N):
            angle = (2 * np.pi * weight * 2 ** (N - 1 - j) / 2 ** N) % (2 * np.pi)
            if not np.isclose(angle, 0):
                qml.ControlledPhaseShift(angle, wires=[A[i], B[j]])


def _adder():
    qml.QFT(wires=B)
    add_in_fourier_space()
    qml.adjoint(qml.QFT)(wires=B)


@qml.qnode(dev)
def _basis(bits):
    qml.BasisState(np.array(bits), wires=range(2 * N))
    _adder()
    return qml.probs(wires=range(2 * N))


@qml.qnode(dev)
def _superposed(bits_b):
    qml.Hadamard(wires=A[-1])
    for i, bit in enumerate(bits_b):
        if bit:
            qml.PauliX(wires=B[i])
    _adder()
    return qml.probs(wires=range(2 * N))


def _dist(p):
    return {format(k, f"0{2 * N}b"): round(float(v), 6) for k, v in enumerate(p) if v > 1e-9}


def add(a: int, b: int) -> tuple[int, int]:
    bits = [int(c) for c in format(a, f"0{N}b") + format(b, f"0{N}b")]
    out = format(int(np.argmax(_basis(bits))), f"0{2 * N}b")
    return int(out[:N], 2), int(out[N:], 2)


def add_superposed_a(b: int = 5) -> dict[str, float]:
    return _dist(_superposed([int(c) for c in format(b, f"0{N}b")]))


if __name__ == "__main__":
    print("a + b mod 8:")
    for a in range(8):
        print("   ", "  ".join(f"{a}+{b}={add(a, b)[1]}" for b in range(8)))
    print("a always unchanged:", all(add(a, b)[0] == a for a in range(8) for b in range(8)))
    print("a = 0 or 1 in superposition, b = 5 -> 'a b':", add_superposed_a(5))

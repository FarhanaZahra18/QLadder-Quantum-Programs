"""L5-03 QFT adder, Draper (Cirq). Same layout and rotations as qiskit_impl.py.
QFT on b uses the built-in cirq.qft (q0-first, inverse=True for the inverse); the addition is hand-built.
"""
import cirq
import numpy as np

N = 3
Q = cirq.LineQubit.range(2 * N)
A, B = Q[:N], Q[N:]


def add_in_fourier_space():
    ops = []
    for i in range(N):
        weight = 2 ** (N - 1 - i)
        for j in range(N):
            angle = (2 * np.pi * weight * 2 ** (N - 1 - j) / 2 ** N) % (2 * np.pi)
            if not np.isclose(angle, 0):
                ops.append(cirq.CZPowGate(exponent=angle / np.pi)(A[i], B[j]))
    return ops


def _adder():
    return [cirq.qft(*B)] + add_in_fourier_space() + [cirq.qft(*B, inverse=True)]


def _probs(prep):
    c = cirq.Circuit(prep + _adder(), cirq.I.on_each(*Q))
    sv = cirq.Simulator(dtype=np.complex128).simulate(c, qubit_order=Q).final_state_vector
    return np.abs(sv) ** 2


def _dist(p):
    return {format(k, f"0{2 * N}b"): round(float(v), 6) for k, v in enumerate(p) if v > 1e-9}


def add(a: int, b: int) -> tuple[int, int]:
    bits = format(a, f"0{N}b") + format(b, f"0{N}b")
    out = format(int(np.argmax(_probs([cirq.X(Q[i]) for i, c in enumerate(bits) if c == "1"]))), f"0{2 * N}b")
    return int(out[:N], 2), int(out[N:], 2)


def add_superposed_a(b: int = 5) -> dict[str, float]:
    prep = [cirq.H(A[-1])] + [cirq.X(B[i]) for i, c in enumerate(format(b, f"0{N}b")) if c == "1"]
    return _dist(_probs(prep))


if __name__ == "__main__":
    print(cirq.Circuit(add_in_fourier_space()))
    print("a + b mod 8:")
    for a in range(8):
        print("   ", "  ".join(f"{a}+{b}={add(a, b)[1]}" for b in range(8)))
    print("a always unchanged:", all(add(a, b)[0] == a for a in range(8) for b in range(8)))
    print("a = 0 or 1 in superposition, b = 5 -> 'a b':", add_superposed_a(5))

# L1-08 · Rotation gates RX, RY, RZ

| | |
|---|---|
| Level | L1 Foundations · 1.2 Single-qubit gates |
| Concept | Turning the qubit by any angle |
| Qubits | 1 |
| Prerequisites | L1-07 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
X, Y and Z are fixed half-turns. Rotations let you turn by **any** angle θ (in **radians**):

| Gate | From \|0⟩ | P(1) |
|---|---|---|
| RX(θ) | cos(θ/2)\|0⟩ − *i* sin(θ/2)\|1⟩ | sin²(θ/2) |
| RY(θ) | cos(θ/2)\|0⟩ + sin(θ/2)\|1⟩ | sin²(θ/2) |
| RZ(θ) | e^(−iθ/2)\|0⟩ | 0 (phase only) |

Useful values: θ = π/3 → P(1) = 0.25 · θ = π/2 → 0.5 · θ = π → 1.

**Surprise:** RX(2π) is not "nothing". It gives −\|0⟩ (a global phase of −1). You need 4π to come back exactly. The minus sign is invisible on its own but matters later (controlled gates).

## Expected output
```
theta      RX|0> P(1)   RY|0> P(1)   RZ|0> P(1)
0             0.000        0.000        0.000
pi/3          0.250        0.250        0.000
pi/2          0.500        0.500        0.000
pi            1.000        1.000        0.000
2pi           0.000        0.000        0.000

RX(pi)|0> = [0.+0.j 0.-1.j]   (= -i|1>: X plus a global phase)
RX(2pi)|0> = [-1.+0.j  0.-0.j]   (= -|0>: a full turn gives a minus sign!)
RZ(pi/2)|+> = [0.5-0.5j 0.5+0.5j]   (phase changes, P(1) stays 0.5)
```

## Run it
```
python levels/L1_foundations/L1_08_rotation_gates/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Syntax | `qc.ry(theta, 0)` | `qml.RY(theta, wires=0)` | `cirq.ry(theta)(q)` |
| Angle position | first | first | inside the gate |

Cirq warning: `cirq.Y**t` is **not** the same as `cirq.ry(t*pi)`. They differ by a global phase. Use `cirq.rx/ry/rz` to match the other two frameworks.

## Buggy variant
`buggy/*_degrees.py`: passes 90 (degrees) to a gate that expects radians. RY(90 rad) gives P(1) ≈ 0.72 instead of 0.5. One of the most common real-world quantum bugs.

## Exercise
Find the angle θ that gives P(1) = 0.25. (Answer in the tests: `test_quarter_probability_angle`.)

## What I learned
- Turning the qubit by any angle.
- Bug to watch for: passes 90 (degrees) to a gate that expects radians. RY(90 rad) gives P(1) ≈ 0.72 instead of 0.5.

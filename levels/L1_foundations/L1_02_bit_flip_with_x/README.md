# L1-02 · Bit flip with X

| | |
|---|---|
| Level | L1 Foundations · 1.1 Qubits & measurement |
| Concept | X is the quantum NOT gate |
| Qubits | 1 |
| Prerequisites | L1-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Starts with |0⟩, applies an **X gate**, and measures 1000 times. X flips |0⟩ to |1⟩, so every result is **1**.

As a matrix: X = [[0, 1], [1, 0]], and X|0⟩ = |1⟩.

## Expected output
```
Counts: {'1': 1000}
```

## Run it
```
python levels/L1_foundations/L1_02_bit_flip_with_x/qiskit_impl.py
python levels/L1_foundations/L1_02_bit_flip_with_x/pennylane_impl.py
python levels/L1_foundations/L1_02_bit_flip_with_x/cirq_impl.py
```

## Framework differences
- **Qiskit:** `qc.x(0)`
- **PennyLane:** `qml.PauliX(wires=0)` (also available as `qml.X`)
- **Cirq:** `cirq.X(q)`

## Buggy variant
`buggy/*_double_x.py`: X is applied twice by copy-paste. Since X·X = I (identity), the flip cancels and every result is **0**.

## Exercise
Predict the output of X applied 3 times, then 4 times. What's the rule?

## What I learned
- X is the quantum NOT gate.
- Bug to watch for: X is applied twice by copy-paste. Since X·X = I (identity), the flip cancels and every result is 0.

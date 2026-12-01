# L1-01 · Create and measure one qubit

| | |
|---|---|
| Level | L1 Foundations · 1.1 Qubits & measurement |
| Concept | A new qubit always starts in \|0⟩ |
| Qubits | 1 |
| Prerequisites | None (start here) |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Creates one qubit and measures it 1000 times. Because nothing changes the qubit, every measurement gives **0**.

## Expected output
```
Counts: {'0': 1000}
```

## Run it
```
python levels/L1_foundations/L1_01_create_and_measure/qiskit_impl.py
python levels/L1_foundations/L1_01_create_and_measure/pennylane_impl.py
python levels/L1_foundations/L1_01_create_and_measure/cirq_impl.py
```

## Framework differences
- **Qiskit:** `measure_all()` makes a classical register called `meas`.
- **PennyLane:** no circuit object; you write a function and return `qml.counts()`.
- **Cirq:** results come back as integers, so we convert them to bit strings.

## Buggy variant
`buggy/*_stray_x.py`: a leftover X gate flips the qubit, so every result is **1**. The test file checks that this bug is caught.

## Exercise
Measure 10 times instead of 1000. Does the result change? Why not?

## What I learned
- A new qubit always starts in |0⟩.
- Bug to watch for: a leftover X gate flips the qubit, so every result is 1. The test file checks that this bug is caught.

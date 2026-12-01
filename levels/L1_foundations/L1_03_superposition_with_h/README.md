# L1-03 · Superposition with H

| | |
|---|---|
| Level | L1 Foundations · 1.1 Qubits & measurement |
| Concept | Equal superposition gives random 50/50 results |
| Qubits | 1 |
| Prerequisites | L1-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Applies a **Hadamard (H)** gate to |0⟩ and measures 1000 times.

H|0⟩ = (|0⟩ + |1⟩)/√2. Both amplitudes are 1/√2, and probability = amplitude², so each outcome has probability **1/2**.

## Expected output
Roughly half and half, and it changes from run to run:
```
Counts: {'0': 496, '1': 504}
```
With `seed=42` you get the same numbers every time (useful for testing). With `seed=None` the numbers change.

## Run it
```
python levels/L1_foundations/L1_03_superposition_with_h/qiskit_impl.py
python levels/L1_foundations/L1_03_superposition_with_h/pennylane_impl.py
python levels/L1_foundations/L1_03_superposition_with_h/cirq_impl.py
```

## Framework differences
- **Qiskit:** `qc.h(0)`
- **PennyLane:** `qml.Hadamard(wires=0)` (also `qml.H`)
- **Cirq:** `cirq.H(q)`
- With seed 42 all three gave 503/497 here, but don't rely on seeds matching across frameworks or library versions.
- Cirq may list `'1'` before `'0'`: dictionary order doesn't matter.

## Testing random programs
This is the first program where the output is random. The test accepts 400–600 ones out of 1000 shots.
Too tight a range and correct code fails by bad luck; too loose and bugs slip through.
(L10 does this properly with a chi-square test.)

## Buggy variant
`buggy/*_wrong_angle.py`: uses RY(π/4) instead of H. It looks like a "half rotation", but P(1) = sin²(π/8) ≈ 0.15, so you get ~85/15, not 50/50.
**Fix:** RY(π/2) or H both give 50/50 from |0⟩.

## Exercise
Run with 10, 100 and 10,000 shots. How far from 50% are you each time?

## What I learned
- Equal superposition gives random 50/50 results.
- Bug to watch for: uses RY(π/4) instead of H. It looks like a "half rotation", but P(1) = sin²(π/8) ≈ 0.15, so you get ~85/15, not 50/50.

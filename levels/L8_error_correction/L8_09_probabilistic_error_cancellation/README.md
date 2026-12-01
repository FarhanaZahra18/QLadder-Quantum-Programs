# L8-09 · Probabilistic error cancellation

| | |
|---|---|
| Level | L8 Error correction · 8.3 Error mitigation |
| Concept | Undo known noise on average with a quasi-probability mix of Pauli insertions, paid for in samples |
| Qubits | 2 |
| Prerequisites | L8-07 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Same program and noise as L8-07: 3 × [RY(0.4) q0 · RY(0.7) q1 · CNOT], ⟨Z₀Z₁⟩, depolarising noise after every gate (p = 0.005 for RY, 0.03 per qubit for CNOT): 12 noise locations.

Depolarising noise shrinks the Bloch vector by f = 1 − 4p/3. Its inverse is a mix of Pauli conjugations with one negative weight:

D_p⁻¹(ρ) = c₀ ρ + c₁ (XρX + YρY + ZρZ),  c₁ = (1 − 1/f)/4 < 0,  c₀ = 1 − 3c₁

| p | c₀ | c₁ | γ = \|c₀\| + 3\|c₁\| |
|---|---|---|---|
| 0.005 | 1.0050 | −0.0017 | 1.010 |
| 0.03 | 1.0313 | −0.0104 | 1.063 |

PEC: at each location insert I, X, Y or Z with probability |c|/γ, run the noisy circuit, multiply by the sign and by γ_total = 1.528. 20 000 samples need only 234 distinct circuits, each simulated once.

| | ⟨Z₀Z₁⟩ |
|---|---|
| ideal | −0.3923 |
| noisy | −0.3319 |
| PEC | −0.3939 ± 0.0027 |

The cost: the error bar grows by γ_total, so about γ_total² ≈ 2.3× more samples for the same precision. γ grows exponentially with the number of noisy gates.

## Expected output
```

     ┌─────────┐     ┌─────────┐     ┌─────────┐     
q_0: ┤ Ry(0.4) ├──■──┤ Ry(0.4) ├──■──┤ Ry(0.4) ├──■──
     ├─────────┤┌─┴─┐├─────────┤┌─┴─┐├─────────┤┌─┴─┐
q_1: ┤ Ry(0.7) ├┤ X ├┤ Ry(0.7) ├┤ X ├┤ Ry(0.7) ├┤ X ├
     └─────────┘└───┘└─────────┘└───┘└─────────┘└───┘
ideal        -0.3923
noisy        -0.3319
PEC          -0.3939 ± 0.0027   (20000 samples, 234 distinct circuits)
gamma_total  1.5278  -> about 2.33x more samples for the same error bar

```

## Run it
```
python levels/L8_error_correction/L8_09_probabilistic_error_cancellation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Noise | `DensityMatrix.evolve(Kraus(...))` | `default.mixed` + `qml.DepolarizingChannel(p)` | `cirq.depolarize(p)` |
| PEC here | by hand | by hand | by hand |
| Built-in PEC | Runtime `resilience` options (not used) | none | none (Mitiq is a separate package) |

## Buggy variant
`buggy/*_ry_correction_missing.py`: the sampled Pauli is inserted only after CNOT noise. At the RY locations it is skipped, but its sign and γ are still counted.

| Test | Catches the bug? |
|---|---|
| 2000 samples, within 3σ of ideal | **no**: −0.3869 ± 0.0083 |
| PEC closer to ideal than noisy | **no** |
| noise-free run | **no** |
| one-qubit noise only (P2 = 0), 20 000 samples | **yes**: −0.3834 ± 0.0009, about 10σ off |
| one X inserted after an RY changes the result | **yes**: it does not |

**Testing lesson:** a small bias hides inside the error bar. Switch noise sources off one at a time, and test a single inserted Pauli without sampling.

## Exercise
Double both noise rates. Predict γ_total and how many samples you need for the same error bar.

## What I learned
- Undo known noise on average with a quasi-probability mix of Pauli insertions, paid for in samples.
- Bug to watch for: the sampled Pauli is inserted only after CNOT noise. At the RY locations it is skipped, but its sign and γ are still counted.
- Testing: a small bias hides inside the error bar. Switch noise sources off one at a time, and test a single inserted Pauli without sampling.

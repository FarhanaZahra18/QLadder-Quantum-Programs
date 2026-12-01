# L1-09 · Interference: H, phase, H

| | |
|---|---|
| Level | L1 Foundations · 1.2 Single-qubit gates |
| Concept | Amplitudes add up or cancel |
| Qubits | 1 |
| Prerequisites | L1-07, L1-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
```
|0> ── H ── P(φ) ── H ── measure
       split  shift   recombine
```
The first H splits the qubit into two "paths" (|0⟩ and |1⟩). The phase gate shifts one path. The second H recombines them, and the amplitudes **add up or cancel**:

**P(1) = sin²(φ/2)**

| φ | Middle gate | Result | Why |
|---|---|---|---|
| 0 | none | always **0** | the two paths cancel on \|1⟩: H·H = I |
| π/2 | S | 50/50 | partial cancellation |
| π | Z | always **1** | the two paths cancel on \|0⟩: H·Z·H = X |

This is the payoff of L1-07: phases you couldn't measure directly now decide the outcome.
Interference is the engine behind almost every quantum algorithm (Deutsch–Jozsa, Grover, QFT…).

![Interference curve](interference.png)

## Expected output
```
   ┌───┐┌────────┐┌───┐
q: ┤ H ├┤ P(π/2) ├┤ H ├
   └───┘└────────┘└───┘
phi = 0 (H H)    P(1) = 0.000   counts: {'0': 1000}
phi = pi/2 (S)   P(1) = 0.500   counts: {'1': 497, '0': 503}
phi = pi (Z)     P(1) = 1.000   counts: {'1': 1000}
```

## Run it
```
python levels/L1_foundations/L1_09_interference/qiskit_impl.py
python levels/L1_foundations/L1_09_interference/plot_interference.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Phase gate P(φ) | `qc.p(phi, 0)` | `qml.PhaseShift(phi, wires=0)` | `cirq.ZPowGate(exponent=phi/pi)` |

Cirq's `ZPowGate` uses "half-turns": exponent 1 = π. That's why we divide by π.

## Buggy variant
`buggy/*_missing_second_h.py`: the second H is missing, so the paths never recombine. It's always 50/50 whatever φ is: the phase has no effect.
Notice: at φ = π/2 the correct and buggy versions give the **same** 50/50, so testing at one angle isn't enough.

## Exercise
Replace P(φ) with Z between the two H gates. Without running it, predict the result. Then check.

## What I learned
- Amplitudes add up or cancel.
- Bug to watch for: the second H is missing, so the paths never recombine. It's always 50/50 whatever φ is: the phase has no effect.

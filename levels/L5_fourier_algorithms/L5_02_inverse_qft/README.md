# L5-02 · Inverse QFT

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.1 Fourier transform |
| Concept | Undo the QFT: reverse the gates, negate the angles; read out a phase |
| Qubits | 3 |
| Prerequisites | L5-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
The inverse of any circuit is the same gates **in reverse order**, each replaced by its inverse. For the QFT (L5-01):

| QFT | QFT† |
|---|---|
| H, then controlled phases +2π/2^m | controlled phases **−2π/2^m**, then H |
| swaps at the end | swaps at the start |

**Main use: phase readout.** A register in the state (1/√N) Σₓ e^(2πi·φx) \|x⟩ is turned into \|φN⟩:

| φ | Result |
|---|---|
| m/8 exactly | m, with probability 1 |
| 0.3 (between 2/8 and 3/8) | mostly 2 (P = 0.58) or 3 (P = 0.26) |

This is the last step of phase estimation (L5-04). The phase state is built here directly: H on each qubit, then P(2π·φ·2^(n−1−j)) on qubit j. In L5-04, controlled-U gates will create it instead.

Checks: matrix = DFT†; QFT followed by QFT† = identity; built-in inverse QFT gives the same matrix.

## Expected output
```

                                                ┌───┐
q_0: ─X──────────────────────■─────────■────────┤ H ├
      │                ┌───┐ │         │P(-π/2) └───┘
q_1: ─┼───────■────────┤ H ├─┼─────────■─────────────
      │ ┌───┐ │P(-π/2) └───┘ │P(-π/4)                
q_2: ─X─┤ H ├─■──────────────■───────────────────────
        └───┘                                        
QFT-dagger == DFT-dagger: True
QFT then QFT-dagger == identity: True
phase readout, phi = m/8 (exact):
   phi = 0/8 -> measured 0 with P = 1.000
   phi = 1/8 -> measured 1 with P = 1.000
   phi = 2/8 -> measured 2 with P = 1.000
   phi = 3/8 -> measured 3 with P = 1.000
   phi = 4/8 -> measured 4 with P = 1.000
   phi = 5/8 -> measured 5 with P = 1.000
   phi = 6/8 -> measured 6 with P = 1.000
   phi = 7/8 -> measured 7 with P = 1.000
phi = 0.3 (not a multiple of 1/8): P(m) = [0.022 0.052 0.578 0.259 0.041 0.019 0.014 0.015] -> peaks near 0.3 x 8 = 2.4

```

## Run it
```
python levels/L5_fourier_algorithms/L5_02_inverse_qft/qiskit_impl.py
```

## Framework differences
| Built-in inverse QFT | Code |
|---|---|
| Qiskit | `QFTGate(n).inverse()`, placed on reversed qubits (little-endian, L5-01) |
| PennyLane | `qml.adjoint(qml.QFT)(wires=...)` |
| Cirq | `cirq.qft(*qubits, inverse=True)` |

## Buggy variant
`buggy/*_angles_not_negated.py`: the gate order is reversed correctly, but the controlled-phase angles keep their **+** sign. Phase readout returns **−m mod 8** instead of m.

| Test | Catches the bug? |
|---|---|
| φ = 0 → 0 | no |
| φ = 1/2 → 4 | no: e^(iπ) = e^(−iπ) = −1, so the sign can't matter |
| any other φ = m/8 (e.g. 1/8 → 7) | **yes** |
| QFT then QFT† = identity | **yes** |

**Testing lesson:** phases 0 and ½ are real (±1) and hide every sign error. Test with complex phases. This is the same lesson as L3-07, now inside a bigger circuit.

## Exercise
Run `readout_probs(0.3)` and `readout_probs(0.31)`. Which outcomes are most likely? How many qubits would you need to tell 0.30 and 0.31 apart?

## What I learned
- Undo the QFT: reverse the gates, negate the angles; read out a phase.
- Bug to watch for: the gate order is reversed correctly, but the controlled-phase angles keep their + sign.
- Testing: phases 0 and ½ are real (±1) and hide every sign error. Test with complex phases. This is the same lesson as L3-07, now inside a bigger circuit.

# L5-12 · Quantum amplitude estimation

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.4 Amplitude estimation |
| Concept | Estimate a probability with phase estimation of the Grover operator |
| Qubits | 4 (3 counting + 1) |
| Prerequisites | L5-04, L4-07 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A = RY(θ) prepares √(1−a)\|0⟩ + √a\|1⟩. Goal: estimate **a = P(\|1⟩)** without sampling A thousands of times.

| Step | What happens |
|---|---|
| Grover operator | Q = A·S0·A†·S_χ, S_χ = flip the sign of the good state \|1⟩, S0 = 2\|0⟩⟨0\| − I |
| Its eigenphases | ±2θ_a with a = sin²(θ_a) (for one qubit, Q = RY(2θ)) |
| Phase estimation | counting qubit j controls Q^(2^(2−j)), then inverse QFT, read m |
| Estimate | â = sin²(πm/8); m and 8 − m give the same â |

Controlled-Q only needs the two reflections controlled: with the control off, A·A† = I.

| a | Result |
|---|---|
| sin²(πk/8): 0.146, 0.5, 0.854 | exact, P = 1 |
| others (0.05, 0.3, 0.7) | spread over nearby â; \|â − a\| ≤ 2π√(a(1−a))/M + π²/M² with P ≥ 8/π² ≈ 0.81 |

Error shrinks like 1/M (M = 2^counting qubits), versus 1/√shots for plain sampling.

## Expected output
```

         ┌───┐      ░                                                                                                                                                                                                                                                       ░                                            ┌───┐
q_0: ────┤ H ├──────░──■─────────────────■────────────────■─────────────────■────────────────■─────────────────■────────────────■─────────────────■─────────────────────────────────────────────────────────────────────────────────────────────────────────────────────────░──X──────────────────────■─────────■────────┤ H ├
         ├───┤      ░  │                 │                │                 │                │                 │                │                 │                                                                                                                         ░  │                ┌───┐ │         │P(-π/2) └───┘
q_1: ────┤ H ├──────░──┼─────────────────┼────────────────┼─────────────────┼────────────────┼─────────────────┼────────────────┼─────────────────┼────────────────■─────────────────■────────────────■─────────────────■───────────────────────────────────────────────────░──┼───────■────────┤ H ├─┼─────────■─────────────
         ├───┤      ░  │                 │                │                 │                │                 │                │                 │                │                 │                │                 │                                                   ░  │ ┌───┐ │P(-π/2) └───┘ │P(-π/4)                
q_2: ────┤ H ├──────░──┼─────────────────┼────────────────┼─────────────────┼────────────────┼─────────────────┼────────────────┼─────────────────┼────────────────┼─────────────────┼────────────────┼─────────────────┼────────────────■─────────────────■────────────────░──X─┤ H ├─■──────────────■───────────────────────
     ┌───┴───┴────┐ ░  │ ┌─────────────┐ │ ┌────────────┐ │ ┌─────────────┐ │ ┌────────────┐ │ ┌─────────────┐ │ ┌────────────┐ │ ┌─────────────┐ │ ┌────────────┐ │ ┌─────────────┐ │ ┌────────────┐ │ ┌─────────────┐ │ ┌────────────┐ │ ┌─────────────┐ │ ┌────────────┐ ░    └───┘                                        
q_3: ┤ Ry(1.1593) ├─░──■─┤ Ry(-1.1593) ├─■─┤ Ry(1.1593) ├─■─┤ Ry(-1.1593) ├─■─┤ Ry(1.1593) ├─■─┤ Ry(-1.1593) ├─■─┤ Ry(1.1593) ├─■─┤ Ry(-1.1593) ├─■─┤ Ry(1.1593) ├─■─┤ Ry(-1.1593) ├─■─┤ Ry(1.1593) ├─■─┤ Ry(-1.1593) ├─■─┤ Ry(1.1593) ├─■─┤ Ry(-1.1593) ├─■─┤ Ry(1.1593) ├─░─────────────────────────────────────────────────
     └────────────┘ ░    └─────────────┘   └────────────┘   └─────────────┘   └────────────┘   └─────────────┘   └────────────┘   └─────────────┘   └────────────┘   └─────────────┘   └────────────┘   └─────────────┘   └────────────┘   └─────────────┘   └────────────┘ ░                                                 
true a  | best a_hat | P(best) | P(|a_hat - a| <= bound) | estimates
0.1464  | 0.1464     | 1.000   | 1.000                   | {0.146447: 1.0}
0.5000  | 0.5000     | 1.000   | 1.000                   | {0.5: 1.0}
0.8536  | 0.8536     | 1.000   | 1.000                   | {0.853553: 1.0}
0.3000  | 0.1464     | 0.473   | 0.913                   | {0.0: 0.052, 0.146447: 0.473, 0.5: 0.388, 0.853553: 0.065, 1.0: 0.022}
0.0500  | 0.1464     | 0.578   | 0.874                   | {0.0: 0.296, 0.146447: 0.578, 0.5: 0.073, 0.853553: 0.037, 1.0: 0.016}
0.7000  | 0.8536     | 0.473   | 0.913                   | {0.0: 0.022, 0.146447: 0.065, 0.5: 0.388, 0.853553: 0.473, 1.0: 0.052}
8 / pi^2 = 0.811

```

## Run it
```
python levels/L5_fourier_algorithms/L5_12_amplitude_estimation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Oracle on control c | `ZGate().control(1, ctrl_state=GOOD)` on [t, c] | `qml.ctrl(qml.PauliZ(c), control=t, control_values=[GOOD])` | `cirq.Z(c).controlled_by(t, control_values=[GOOD])` |
| Inverse QFT | hand-built | `qml.adjoint(qml.QFT)` | `cirq.qft(…, inverse=True)` |
| Built-in | `qiskit_algorithms` has AE classes (not used) | QPE template (not used) | none |

## Buggy variant
`buggy/*_oracle_marks_wrong_state.py`: the oracle flips the sign of \|0⟩ instead of the good state \|1⟩. Q becomes −Q, every eigenphase shifts by π, and the circuit estimates **1 − a**.

| Test | Catches the bug? |
|---|---|
| a = 0.5 | **no**: 1 − a = a |
| estimates are in [0, 1] and sum to 1 | **no** |
| a = 0.146 (should be exact) | **yes**: gives 0.854 |
| error bound with P ≥ 8/π², a = 0.3 | **yes**: P = 0.476 |

**Testing lesson:** a = 0.5 is a symmetric input that hides "good vs bad swapped" bugs (like a palindrome in L3). Always test an asymmetric value.

## Exercise
Add a 4th counting qubit (M = 16). Predict the best â for a = 0.3, then run it. How does P(within bound) change?

## What I learned
- Estimate a probability with phase estimation of the Grover operator.
- Bug to watch for: the oracle flips the sign of |0⟩ instead of the good state |1⟩.
- Testing: a = 0.5 is a symmetric input that hides "good vs bad swapped" bugs (like a palindrome in L3). Always test an asymmetric value.

# L8-05 · Repetition code: distance and threshold

| | |
|---|---|
| Level | L8 Error correction · 8.2 Larger codes |
| Concept | A longer code helps only below the threshold; overhead is d physical qubits per logical bit |
| Qubits | 3, 5, 7 |
| Prerequisites | L8-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Encodes one bit as |0…0⟩ or |1…1⟩ on d = 3, 5, 7 qubits, flips each qubit with probability p, and decodes the exact outcome distribution by majority vote. The code fails when more than half the qubits flip:

P_L(d, p) = Σ_{k > d/2} C(d, k) pᵏ (1 − p)^(d−k)

| p | d = 3 | d = 5 | d = 7 |
|---|---|---|---|
| 0.05 | 0.0073 | 0.0012 | 0.0002 |
| 0.2 | 0.104 | 0.058 | 0.033 |
| 0.5 | 0.5 | 0.5 | 0.5 |
| 0.6 | 0.648 | 0.683 | 0.710 |

All curves cross at p = 0.5 (the threshold). Below it, adding qubits lowers the error; above it, adding qubits makes it worse. Overhead: to reach 10⁻⁶, p = 0.01 needs d = 7, p = 0.1 needs d = 23. This code protects against bit flips only.

## Expected output
```

     ┌───┐                    
q_0: ┤ X ├──■────■────■────■──
     └───┘┌─┴─┐  │    │    │  
q_1: ─────┤ X ├──┼────┼────┼──
          └───┘┌─┴─┐  │    │  
q_2: ──────────┤ X ├──┼────┼──
               └───┘┌─┴─┐  │  
q_3: ───────────────┤ X ├──┼──
                    └───┘┌─┴─┐
q_4: ────────────────────┤ X ├
                         └───┘
p      | d = 3 (sim / formula) | d = 5 (sim / formula) | d = 7 (sim / formula)
0.01   | 0.00030 / 0.00030 | 0.00001 / 0.00001 | 0.00000 / 0.00000
0.05   | 0.00725 / 0.00725 | 0.00116 / 0.00116 | 0.00019 / 0.00019
0.1    | 0.02800 / 0.02800 | 0.00856 / 0.00856 | 0.00273 / 0.00273
0.2    | 0.10400 / 0.10400 | 0.05792 / 0.05792 | 0.03334 / 0.03334
0.3    | 0.21600 / 0.21600 | 0.16308 / 0.16308 | 0.12604 / 0.12604
0.5    | 0.50000 / 0.50000 | 0.50000 / 0.50000 | 0.50000 / 0.50000
0.6    | 0.64800 / 0.64800 | 0.68256 / 0.68256 | 0.71021 / 0.71021
threshold: every distance gives 0.5 at p = 0.5; below it longer codes win, above it they lose
overhead: p = 0.01, target logical error 1e-6 -> distance 7
overhead: p = 0.1, target logical error 1e-6 -> distance 23

```

## Run it
```
python levels/L8_error_correction/L8_05_repetition_code_threshold/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Bit-flip noise | `Kraus([...])` evolved on a `DensityMatrix` | `qml.BitFlip(p)` on `default.mixed` | `cirq.bit_flip(p)` with `DensityMatrixSimulator` |
| Outcome distribution | `rho.reverse_qargs().probabilities()` | `qml.probs(wires=range(d))` | diagonal of `final_density_matrix` |

## Buggy variant
`buggy/*_majority_vote_off_by_one.py`: the decoder returns 1 when `sum(bits) > d//2 - 1`, so d//2 ones already count as a majority.

| Test | Catches the bug? |
|---|---|
| no noise (p = 0) | **no** |
| longer code is better at p = 0.1 | **no**: still true for both states |
| logical error below p, for \|1⟩ | **no**: \|1⟩ is even better than it should be |
| match the formula, \|0⟩ | **yes**: 0.271 instead of 0.028 at d = 3 |
| \|0⟩ and \|1⟩ give the same error | **yes** |
| error is 0.5 at the threshold | **yes**: 7/8 for \|0⟩ at d = 3 |

**Testing lesson:** a decoder bug can keep every trend right. Test both logical states and compare with the exact formula, not only "bigger is better".

## Exercise
For d = 4 (even), what should the decoder do with two 1s and two 0s? Predict P_L at p = 0.1 for both tie rules.

## What I learned
- A longer code helps only below the threshold; overhead is d physical qubits per logical bit.
- Bug to watch for: the decoder returns 1 when `sum(bits) > d//2 - 1`, so d//2 ones already count as a majority.
- Testing: a decoder bug can keep every trend right. Test both logical states and compare with the exact formula, not only "bigger is better".

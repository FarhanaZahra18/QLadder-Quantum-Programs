# L8-06 · Small surface code (distance 3)

| | |
|---|---|
| Level | L8 Error correction · 8.2 Larger codes |
| Concept | Rotated surface code: 9 data + 8 measurement qubits, local weight-4 and weight-2 stabilisers |
| Qubits | 17 |
| Prerequisites | L8-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
```
data grid      X-type stabilisers          Z-type stabilisers
0 1 2          0134, 4578 (bulk)           1245, 3467 (bulk)
3 4 5          12, 67 (top, bottom)        03, 58 (left, right)
6 7 8
```
Logical Z = Z₀Z₁Z₂ (a row), logical X = X₀X₃X₆ (a column): weight 3, so distance 3.

Each stabiliser has its own measurement qubit (9–16): CNOTs data → ancilla for Z-type, H · CNOTs ancilla → data · H for X-type. The 8-bit syndrome goes through a lookup table built from the supports.

| Error | Z-type bits | X-type bits | Fix |
|---|---|---|---|
| X on q4 | 1100 | 0000 | X on q4 |
| Z on q0 | 0000 | 1000 | Z on q0 |
| Y on q8 | 0001 | 0100 | X on q8, Z on q5 |

The last fix is Z on q5, not q8: Z₅ and Z₈ give the same syndrome, and Z₅Z₈ is a stabiliser, so either fix works. All 27 single-qubit errors are corrected for |0_L⟩ and |+_L⟩.

Simulated exactly as a 17-qubit state vector with a lookup decoder (no Stim or PyMatching needed at distance 3).

## Expected output
```

stabilisers on |0_L>: [1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0, 1.0]
X on q4: syndrome Z 1100 X 0000 -> fix (4, None)
Z on q0: syndrome Z 0000 X 1000 -> fix (None, 0)
Y on q8: syndrome Z 0001 X 0100 -> fix (8, 5)
|0_L>: all 27 single-qubit errors, worst logical value +1.000000
|+_L>: all 27 single-qubit errors, worst logical value +1.000000

```

## Run it
```
python levels/L8_error_correction/L8_06_surface_code_distance_3/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Ancilla probability | `Statevector.probabilities([a])` | `qml.probs(wires=a)` for each ancilla | sum of \|ψ\|² over the other 16 qubits |
| Logical readout | `expectation_value(SparsePauliOp)`, labels q16…q0 | `qml.expval(Z(0) @ Z(1) @ Z(2))` | `PauliString.expectation_from_state_vector` |

Do not apply a 17-qubit `SparsePauliOp` with `Statevector.evolve`: it builds a dense 2¹⁷ × 2¹⁷ matrix. Add the fix as gates instead.

## Buggy variant
`buggy/*_wrong_stabiliser_layout.py`: the bottom X-type boundary stabiliser is measured on qubits 7, 8 instead of 6, 7.

| Test | Catches the bug? |
|---|---|
| no error | **no** |
| any single error on \|0_L⟩ (all 27) | **no** |
| errors on \|+_L⟩ except Z or Y on q6 | **no** |
| Z or Y on q6, \|+_L⟩ | **yes**: syndrome 00000000, logical X flips |
| every stabiliser is +1 on a code state | **yes**: X₇X₈ gives 0 |

**Testing lesson:** test both |0_L⟩ and |+_L⟩. A layout bug in the X-type stabilisers is invisible on |0_L⟩, because Z errors do nothing to logical Z.

## Exercise
Apply X on q0 and X on q3 together. Predict the syndrome, the fix, and whether |0_L⟩ survives.

## What I learned
- Rotated surface code: 9 data + 8 measurement qubits, local weight-4 and weight-2 stabilisers.
- Bug to watch for: the bottom X-type boundary stabiliser is measured on qubits 7, 8 instead of 6, 7.
- Testing: test both |0_L⟩ and |+_L⟩. A layout bug in the X-type stabilisers is invisible on |0_L⟩, because Z errors do nothing to logical Z.

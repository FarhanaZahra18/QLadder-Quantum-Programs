# L8-10 · Randomised compiling (Pauli twirling)

| | |
|---|---|
| Level | L8 Error correction · 8.3 Error mitigation |
| Concept | Random Pauli frames turn a coherent error into a random (Pauli) one, which accumulates far more slowly |
| Qubits | 2 |
| Prerequisites | L7-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
RY(0.4) q0 · RY(0.7) q1, then L CNOTs. Each CNOT carries a coherent over-rotation RX(0.15) on its target.

- **Coherent:** X on the target commutes with CNOT, so the errors add up to RX(0.15·L). Amplitudes add, so infidelity grows like L².
- **Twirled:** before each CNOT a random Pauli pair P_a ⊗ P_b, after it P_c ⊗ P_d = CNOT (P_a ⊗ P_b) CNOT. Without error the circuit is unchanged. Averaged over the 16 frames the error becomes "X on q1 with probability sin²(0.075)". Probabilities add, so infidelity grows like L.

| X_c | Z_c | X_t | Z_t |
|---|---|---|---|
| X_c X_t | Z_c | X_t | Z_c Z_t |

| Layers | Coherent | Twirled (predicted) |
|---|---|---|
| 1 | 0.0033 | 0.0033 |
| 2 | 0.0131 | 0.0065 |
| 4 | 0.0511 | 0.0129 |
| 8 | 0.1865 | 0.0253 |

Sampled with 400 frame sequences per depth; for 1 and 2 layers all 16 and 256 sequences are averaged and match the prediction exactly.

## Expected output
```

     ┌─────────┐┌───┐        ┌───┐         
q_0: ┤ Ry(0.4) ├┤ X ├──■─────┤ Y ├─────────
     ├─────────┤├───┤┌─┴─┐┌──┴───┴───┐┌───┐
q_1: ┤ Ry(0.7) ├┤ Z ├┤ X ├┤ Rx(0.15) ├┤ Y ├
     └─────────┘└───┘└───┘└──────────┘└───┘
layers | coherent (sim / predicted) | twirled, 400 frames (sim / predicted)
     1 | 0.00328 / 0.00328        | 0.00328 / 0.00328
     2 | 0.01306 / 0.01306        | 0.00660 / 0.00653
     4 | 0.05109 / 0.05109        | 0.01439 / 0.01292
     8 | 0.18651 / 0.18651        | 0.02364 / 0.02527
all 256 frames for 2 layers: 0.006532

```

## Run it
```
python levels/L8_error_correction/L8_10_randomised_compiling/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| State | `Statevector(qc.reverse_bits())` | `qml.state()` | `Simulator.simulate(...).final_state_vector` |
| Built-in twirling | Runtime option `twirling` (not used) | none | none (Mitiq is a separate package) |
| Twirling here | by hand | by hand | by hand |

## Buggy variant
`buggy/*_kickback_missing.py`: the frame is propagated without phase kickback, so Z on the target stays Z_t instead of becoming Z_c Z_t.

| Test | Catches the bug? |
|---|---|
| untwirled (coherent) results | **no** |
| frames with I or X on the target | **no** |
| twirled beats coherent at 8 layers | **no**: 0.095 vs 0.187 |
| twirled with no error | **yes**: 0.075 instead of 0 |
| propagated frame equals CNOT · P · CNOT | **yes** |

**Testing lesson:** twirling must be invisible when there is no error. Check every frame at ε = 0 before looking at how much it helps.

## Exercise
Replace the error with RZ(0.15) on the control. Does it still add up coherently without twirling? Predict, then run.

## What I learned
- Random Pauli frames turn a coherent error into a random (Pauli) one, which accumulates far more slowly.
- Bug to watch for: the frame is propagated without phase kickback, so Z on the target stays Z_t instead of becoming Z_c Z_t.
- Testing: twirling must be invisible when there is no error. Check every frame at ε = 0 before looking at how much it helps.

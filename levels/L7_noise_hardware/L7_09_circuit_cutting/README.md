# L7-09 · Circuit cutting

| | |
|---|---|
| Level | L7 Noise & hardware · 7.2 Compilation |
| Concept | Split a circuit into smaller fragments by cutting a wire, then recombine the fragment results |
| Qubits | 4 (fragments of 2 and 3) |
| Prerequisites | L7-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Circuit: RY(a) q0 · RY(b) q1 · CZ 0–1 **| cut on q1 |** RY(c) q1 · CNOT 1 → 2 · CNOT 2 → 3, with a = 0.7, b = 0.5, c = 2.4.
Observable: Z0 Z3. By hand: ⟨Z0 Z3⟩ = cos a cos b cos c − sin b sin c = −0.8188.

The cut replaces the wire with the identity ρ = ½ Σ_P Tr(Pρ) P, P ∈ {I, X, Y, Z}:

| P | Upstream (q0, q1): measure | Downstream (q1, q2, q3): prepare q1 in |
|---|---|---|
| I | ⟨Z0⟩ | \|0⟩ + \|1⟩ |
| Z | ⟨Z0 Z1⟩ | \|0⟩ − \|1⟩ |
| X | ⟨Z0 X1⟩ | 2\|+⟩ − (\|0⟩ + \|1⟩) |
| Y | ⟨Z0 Y1⟩ | 2\|i⟩ − (\|0⟩ + \|1⟩) |

Result = ½ Σ_P (upstream value) × (downstream combination). This needs 4 upstream and 4 downstream fragment runs instead of one 4-qubit run.

Exact values are used here. With shots, each cut multiplies the shots needed by roughly 4² = 16, so a few cuts are already costly.

## Expected output
```

     ┌─────────┐                        
q_0: ┤ Ry(0.7) ├─■──────────────────────
     ├─────────┤ │ ┌─────────┐          
q_1: ┤ Ry(0.5) ├─■─┤ Ry(2.4) ├──■───────
     └─────────┘   └─────────┘┌─┴─┐     
q_2: ─────────────────────────┤ X ├──■──
                              └───┘┌─┴─┐
q_3: ──────────────────────────────┤ X ├
                                   └───┘
upstream <Z0 P1>: {'I': 0.7648, 'X': 0.4794, 'Y': 0.0, 'Z': 0.6712}
downstream <Z3> per preparation: {'0': -0.7374, '1': 0.7374, '+': -0.6755, 'i': 0.0}
cut result  <Z0 Z3>: -0.818782
uncut result <Z0 Z3>: -0.818782

```

## Run it
```
python levels/L7_noise_hardware/L7_09_circuit_cutting/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 8 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_09_hardware.py`.

|  | ⟨Z0 Z3⟩ |
|---|---|
| from the two fragments (cut) | -0.752 |
| uncut circuit | -0.754 |
| ideal | -0.819 |

Cutting reproduces the uncut result on the same device. Both are pulled towards 0 by noise.

```
python levels/L7_noise_hardware/L7_09_circuit_cutting/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Here | `Statevector.expectation_value(SparsePauliOp)`, labels q1 q0 | `qml.expval(Z(0) @ P(1))` | `PauliString.expectation_from_state_vector` |
| Built-in cutting | `qiskit-addon-cutting` (separate package, not used) | `qml.cut_circuit` with `qml.WireCut` (not used) | none |

## Buggy variant
`buggy/*_recombination_weight_halved.py`: the four terms are averaged (factor ¼) instead of using the identity's factor ½.

| Test | Catches the bug? |
|---|---|
| cut = uncut for a = π/2, b = 0 | **no**: the true value is 0, and half of 0 is 0 |
| cut result has the right sign | **no** |
| fragment values | **no**: the bug is only in the recombination |
| cut = uncut at the main angles | **yes**: −0.4094 instead of −0.8188 |

**Testing lesson:** a test whose expected value is 0 cannot catch a wrong scale factor. Use cases with a large nonzero answer.

## Exercise
Set b = 0. Predict first: which upstream values become 0, and does the X term still matter?

## What I learned
- Split a circuit into smaller fragments by cutting a wire, then recombine the fragment results.
- Bug to watch for: the four terms are averaged (factor ¼) instead of using the identity's factor ½.
- Testing: a test whose expected value is 0 cannot catch a wrong scale factor. Use cases with a large nonzero answer.
- On IBM hardware the cut circuit reproduced the uncut result (-0.752 vs -0.754); both were pulled towards 0 by noise.

# L8-07 · Zero-noise extrapolation

| | |
|---|---|
| Level | L8 Error correction · 8.3 Error mitigation |
| Concept | Measure at deliberately increased noise, then extrapolate the result back to zero noise |
| Qubits | 2 |
| Prerequisites | L7-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Program: 3 × (RY(0.4) q0 · RY(0.7) q1 · CNOT 0→1); observable ⟨Z0 Z1⟩, ideal −0.3923.
Noise: depolarising after every gate, 0.005 for one-qubit gates and 0.03 (per qubit) for CNOTs.

| Step | How |
|---|---|
| Scale the noise | fold every gate: G → G (G†G)ᵏ. Same operation, but each gate's noise happens 2k + 1 times: λ = 1, 3, 5 |
| Measure | ⟨Z0 Z1⟩ at each λ |
| Extrapolate | fit a curve through the points and read it at λ = 0 (linear, or Richardson = the parabola through all three) |

| λ | 1 | 3 | 5 | → 0, linear | → 0, Richardson | ideal |
|---|---|---|---|---|---|---|
| ⟨Z0 Z1⟩ | −0.332 | −0.234 | −0.166 | −0.368 | **−0.392** | −0.392 |

Error: raw 0.060, Richardson 0.0006. ZNE costs extra circuits and amplifies shot noise; it cannot remove noise that folding does not scale (such as readout error).

## Expected output
```

     ┌─────────┐     ┌─────────┐     ┌─────────┐     
q_0: ┤ Ry(0.4) ├──■──┤ Ry(0.4) ├──■──┤ Ry(0.4) ├──■──
     ├─────────┤┌─┴─┐├─────────┤┌─┴─┐├─────────┤┌─┴─┐
q_1: ┤ Ry(0.7) ├┤ X ├┤ Ry(0.7) ├┤ X ├┤ Ry(0.7) ├┤ X ├
     └─────────┘└───┘└─────────┘└───┘└─────────┘└───┘
folded once (lambda = 3): 27 gates instead of 9
ideal <Z0 Z1> = -0.3923
  lambda = 1: -0.3319
  lambda = 3: -0.2344
  lambda = 5: -0.1663
ZNE linear: -0.3684 | ZNE Richardson: -0.3916
error: raw 0.0604, Richardson 0.0006

```

## Run it
```
python levels/L8_error_correction/L8_07_zero_noise_extrapolation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Noise | `DensityMatrix.evolve(Kraus(...))` | `default.mixed` + `qml.DepolarizingChannel(p)` | `cirq.depolarize(p)` |
| Folding here | by hand | by hand | by hand |
| Built-in ZNE | none in Qiskit itself (Runtime option `resilience_level`, not used) | `qml.noise.fold_global`, `qml.transforms.mitigate_with_zne` (not used) | none (Mitiq is a separate package) |

## Buggy variant
`buggy/*_folding_uneven.py`: only the CNOTs are folded; one-qubit gates are not.

| Test | Catches the bug? |
|---|---|
| noise model with CNOT noise only | **no**: unfolded noiseless gates change nothing |
| noise grows with λ | **no** |
| folded circuit has the same ideal result | **no** |
| one-qubit noise 0.005 as well: ZNE error < 0.003 | **yes**: error 0.009 (15 times worse) |

**Testing lesson:** test a mitigation method with the full noise model. A simplified noise model can hide exactly the noise that a bug forgets to scale.

## Exercise
Use λ = 1, 3, 5, 7 with a cubic Richardson fit. Predict first: does the error get smaller, and what happens to shot noise?

## What I learned
_(Write your own notes here.)_

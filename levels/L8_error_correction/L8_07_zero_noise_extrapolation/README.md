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

## Real hardware
Run on **ibm_marrakesh** (IBM Heron r2) on 2026-11-20, job `dc07i25hdvas73bj398g`, physical qubits [0, 1], 12 circuits × 4096 shots (12-CNOT version, ideal ⟨Z0 Z1⟩ = -0.904; λ = 1, 3, 5 with 12, 36, 60 CZs). Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L8_07_hardware.py`.

| Folding | λ = 1 | λ = 3 | λ = 5 | → 0, linear | → 0, Richardson |
|---|---|---|---|---|---|
| every gate (correct) | -0.807 | -0.674 | -0.558 | -0.867 | -0.881 |
| CNOTs only (buggy) | -0.814 | -0.691 | -0.548 | -0.884 | -0.869 |

Error against the ideal: raw 0.096, linear 0.037, Richardson 0.023: ZNE removes about three quarters of the error. What remains is mostly readout error, which folding does not scale: IBM's calibration gives 0.022 and 0.019 for these qubits, enough to shrink ⟨Z0 Z1⟩ by about 4 % (correcting it is L8-08). On this device the buggy folding gives almost the same answer, because one-qubit gates are about 10 times better than two-qubit gates: the bug only shows when one-qubit noise matters, as in the simulation.

```
python levels/L8_error_correction/L8_07_zero_noise_extrapolation/hardware.py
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
- Measure at deliberately increased noise, then extrapolate the result back to zero noise.
- Bug to watch for: only the CNOTs are folded; one-qubit gates are not.
- Testing: test a mitigation method with the full noise model. A simplified noise model can hide exactly the noise that a bug forgets to scale.
- On IBM hardware ZNE removed about three quarters of the error; what remained was mostly readout error.

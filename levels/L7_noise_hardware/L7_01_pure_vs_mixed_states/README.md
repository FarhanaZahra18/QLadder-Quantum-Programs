# L7-01 · Pure vs mixed states

| | |
|---|---|
| Level | L7 Noise & hardware · 7.1 Noise |
| Concept | Density matrices: purity, Bloch-vector length, entropy |
| Qubits | 1 (2 for the entangled-pair case) |
| Prerequisites | L2-11 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A density matrix ρ describes what we know about a qubit, including classical uncertainty.

| Property | Pure state | Maximally mixed I/2 |
|---|---|---|
| Tr(ρ) | 1 | 1 |
| purity Tr(ρ²) | 1 | ½ |
| Bloch length \|r\| | 1 | 0 |
| entropy S = −Σ λ log₂ λ | 0 | 1 |

purity = (1 + \|r\|²)/2, and a valid ρ is Hermitian, has trace 1 and has no negative eigenvalues.

| Way to make ρ | Here | Mixed? |
|---|---|---|
| pure state | RY(θ)·P(φ)\|0⟩ | no |
| classical mixture | p·\|a⟩⟨a\| + (1 − p)·\|b⟩⟨b\| (a coin chooses which state was prepared) | yes |
| half of an entangled pair | RY(θ) on q0, CNOT, trace out q1 | yes, unless θ = 0 or π |

\|0⟩ and \|1⟩ 50/50 gives I/2, the same ρ as half of a Bell pair (θ = π/2): two different stories, one density matrix.

## Expected output
```

     ┌─────────┐     
q_0: ┤ Ry(π/3) ├──■──
     └─────────┘┌─┴─┐
q_1: ───────────┤ X ├
                └───┘
pure states RY(theta) P(phi)|0>:
  theta 0.000, phi +0.00: Tr 1.000 | purity 1.000 | |r| 1.000 | S 0.000 | valid True
  theta 1.571, phi +0.00: Tr 1.000 | purity 1.000 | |r| 1.000 | S 0.000 | valid True
  theta 1.100, phi +0.70: Tr 1.000 | purity 1.000 | |r| 1.000 | S 0.000 | valid True
  theta 3.142, phi +0.30: Tr 1.000 | purity 1.000 | |r| 1.000 | S 0.000 | valid True
mixtures p|a><a| + (1-p)|b><b|:
  p 0.5, a (0.0, 0.0), b (3.14, 0.0): Tr 1.000 | purity 0.500 | |r| 0.000 | S 1.000 | valid True
  p 0.5, a (0.0, 0.0), b (1.57, 0.0): Tr 1.000 | purity 0.750 | |r| 0.707 | S 0.601 | valid True
  p 0.3, a (0.0, 0.0), b (1.57, 0.0): Tr 1.000 | purity 0.790 | |r| 0.762 | S 0.527 | valid True
  p 0.8, a (1.1, 0.7), b (2.0, -1.2): Tr 1.000 | purity 0.768 | |r| 0.732 | S 0.568 | valid True
q0 of RY(theta) q0, CNOT (q1 traced out):
  theta 0.000: Tr 1.000 | purity 1.000 | |r| 1.000 | S 0.000 | valid True
  theta 1.047: Tr 1.000 | purity 0.625 | |r| 0.500 | S 0.811 | valid True
  theta 1.571: Tr 1.000 | purity 0.500 | |r| 0.000 | S 1.000 | valid True
  theta 2.400: Tr 1.000 | purity 0.772 | |r| 0.737 | S 0.561 | valid True
rho for |0>,|1> 50/50:
 [[0.5+0.j 0. +0.j]
 [0. +0.j 0.5+0.j]]

```

## Run it
```
python levels/L7_noise_hardware/L7_01_pure_vs_mixed_states/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 24 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_01_hardware.py`.

| State | Bloch vector (measured) | Ideal | Purity | Ideal purity |
|---|---|---|---|---|
| pure0 | (-0.01, -0.01, 0.98) | (0.00, 0.00, 1.00) | 0.977 | 1.000 |
| pure1 | (0.97, -0.01, 0.01) | (1.00, 0.00, 0.00) | 0.974 | 1.000 |
| pure2 | (0.65, 0.54, 0.46) | (0.68, 0.57, 0.45) | 0.960 | 1.000 |
| pure3 | (-0.01, 0.00, -0.97) | (0.00, 0.00, -1.00) | 0.971 | 1.000 |
| reduced0 | (-0.02, 0.01, 0.98) | (0.00, 0.00, 1.00) | 0.977 | 1.000 |
| reduced1 | (0.01, -0.01, 0.51) | (0.00, 0.00, 0.50) | 0.628 | 0.625 |
| reduced2 | (0.02, -0.01, -0.02) | (0.00, 0.00, 0.00) | 0.500 | 0.500 |
| reduced3 | (0.03, 0.00, -0.70) | (0.00, 0.00, -0.74) | 0.749 | 0.772 |
| mixture of \|0⟩ and \|1⟩, 50/50 | (-0.01, -0.00, 0.00) | (0, 0, 0) | 0.500 | 0.5 |

Measured in the X, Y and Z bases (3 circuits per state). Pure states come out slightly mixed (purity 0.96-0.98) because of device noise.

```
python levels/L7_noise_hardware/L7_01_pure_vs_mixed_states/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| ρ of a circuit | `DensityMatrix.from_instruction(qc)` | `return qml.density_matrix(wires=[0])` | `DensityMatrixSimulator().simulate(c).final_density_matrix` |
| Trace out q1 | `partial_trace(rho, [1])` | built in: `qml.density_matrix(wires=[0])` | `cirq.partial_trace(rho.reshape(2, 2, 2, 2), keep_indices=[0])` |

## Buggy variant
`buggy/*_trace_not_one.py`: the mixture uses p for both weights, so Tr(ρ) = 2p.

| Test | Catches the bug? |
|---|---|
| 50/50 mixtures (p = 0.5) | **no**: 2p = 1 |
| pure states and entangled-pair states | **no**: not affected |
| p = 0.3: Tr(ρ) = 1 | **yes**: 0.6 |
| "is ρ a valid density matrix?" | **yes** |

**Testing lesson:** p = 0.5 is the symmetric case that hides weighting bugs. Check Tr(ρ) = 1 for every ρ you build, with unequal weights.

## Exercise
Mix \|0⟩ and \|+⟩ with p = 0.5. Predict the Bloch vector before running it. Which pure state has the same direction?

## What I learned
- Density matrices: purity, Bloch-vector length, entropy.
- Bug to watch for: the mixture uses p for both weights, so Tr(ρ) = 2p.
- Testing: p = 0.5 is the symmetric case that hides weighting bugs. Check Tr(ρ) = 1 for every ρ you build, with unequal weights.
- On IBM hardware pure states came out slightly mixed (purity 0.96-0.98) because of device noise.

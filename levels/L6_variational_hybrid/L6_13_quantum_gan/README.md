# L6-13 · Quantum GAN

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.3 Quantum ML |
| Concept | A generator circuit learns a distribution by playing against a discriminator |
| Qubits | 3 (2 generator + 1 discriminator) |
| Prerequisites | L6-09 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Part | Circuit | Output |
|---|---|---|
| Generator (q0, q1) | RY·RY, CNOT, RY·RY (4 angles) | Born distribution p_G(x), x ∈ {00, 01, 10, 11} |
| Discriminator (q2) | RY(φₓ) on q2, controlled on (q0, q1) = x, for each x | D(x) = P(q2 = 1 \| x) = sin²(φₓ/2) |
| Both together | generator, then discriminator | P(q2 = 1) = Σ p_G(x)·D(x), the "fake" score |

Real data: P_real = [0.1, 0.4, 0.4, 0.1].

| Each step | Ascends |
|---|---|
| discriminator | Σ P_real(x)·log D(x) + p_G(x)·log(1 − D(x)) |
| generator | Σ p_G(x)·log D(x) (non-saturating GAN loss) |

Gradients by parameter shift; lr 0.3 (generator) and 1.0 (discriminator), 100 steps.

At equilibrium p_G = P_real and D(x) = ½: the discriminator can no longer tell real from fake.

All 4 D(x) come from **one** circuit: H·H on q0, q1 puts every x in with weight ¼, so P(x, q2 = 1) = D(x)/4.

## Expected output
```

     ┌─────────┐     ┌─────────┐                                            
q_0: ┤ Ry(0.1) ├──■──┤ Ry(0.3) ├─────o──────────o──────────■──────────■─────
     ├─────────┤┌─┴─┐├─────────┤     │          │          │          │     
q_1: ┤ Ry(0.2) ├┤ X ├┤ Ry(0.4) ├─────o──────────■──────────o──────────■─────
     └─────────┘└───┘└─────────┘┌────┴────┐┌────┴────┐┌────┴────┐┌────┴────┐
q_2: ───────────────────────────┤ Ry(π/2) ├┤ Ry(π/2) ├┤ Ry(π/2) ├┤ Ry(π/2) ├
                                └─────────┘└─────────┘└─────────┘└─────────┘
step | KL(real || generated) | real score - fake score
   1 | 1.46387              | +0.36200
  11 | 0.79804              | +0.21008
  26 | 0.46918              | +0.16555
  51 | 0.04700              | +0.02752
 100 | 0.00000              | +0.00000
target    : [0.1, 0.4, 0.4, 0.1]
generated : [0.0999, 0.4, 0.4001, 0.1]
D(x)      : [0.5005, 0.5, 0.4999, 0.5003] (1/2 = cannot tell real from fake)
fake score from the 3-qubit circuit 0.5000 = sum p_G(x) D(x) = 0.5000

```

## Run it
```
python levels/L6_variational_hybrid/L6_13_quantum_gan/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| RY controlled on x | `RYGate(φ).control(2, ctrl_state=x[::-1])` (little-endian string) | `qml.ctrl(qml.RY(φ, 2), control=[0, 1], control_values=…)` | `cirq.ry(φ).on(q2).controlled_by(q0, q1, control_values=…)` |
| Built-in QGAN | `qiskit_machine_learning` (separate, not used) | none | none |

## Buggy variant
`buggy/*_generator_never_updated.py`: the generator step computes the new angles but returns the old ones.

| Test | Catches the bug? |
|---|---|
| training runs without errors | **no** |
| discriminator gets better (real score − fake score grows) | **no**: 0.41 → 0.63 |
| generator angles changed | **yes**: identical to the start |
| KL(real ‖ generated) falls | **yes**: stuck at 1.88 (correct: about 0) |

**Testing lesson:** in a two-player training loop, one player improving is not progress. Check that each player's parameters actually change, and measure the goal (here, distance to the real distribution) directly.

## Exercise
Change the target to [0.25, 0.25, 0.25, 0.25]. Predict first: which generator angles reach it? Then try [0.5, 0, 0, 0.5] (a Bell-like distribution): can this generator make it?

## What I learned
- A generator circuit learns a distribution by playing against a discriminator.
- Bug to watch for: the generator step computes the new angles but returns the old ones.
- Testing: in a two-player training loop, one player improving is not progress. Check that each player's parameters actually change, and measure the goal (here, distance to the real distribution) directly.

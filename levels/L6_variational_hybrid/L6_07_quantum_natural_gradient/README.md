# L6-07 · Quantum natural gradient

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.2 Optimisation |
| Concept | Geometry-aware training: rescale the gradient by how much the state changes |
| Qubits | 2 |
| Prerequisites | L6-02, L6-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Plain gradient descent treats a step of 0.1 rad in every angle as the same size. But some angles change the **state** a lot and others hardly at all. The quantum natural gradient (QNG) corrects for this with the **Fubini–Study metric** g:

g_ij = Re[ ⟨∂ᵢψ\|∂ⱼψ⟩ − ⟨∂ᵢψ\|ψ⟩⟨ψ\|∂ⱼψ⟩ ],  with \|∂ᵢψ⟩ = ½·\|ψ(θ + π·eᵢ)⟩ exactly

| Method | Update |
|---|---|
| vanilla | θ ← θ − η·∇E |
| QNG | θ ← θ − η·(g + λI)⁻¹·∇E,  λ = 0.01 |

Ansatz: RY(t0) q0, RY(t1) q1, CNOT, RZ(t2) q0, RZ(t3) q1. Cost H = 0.8·X0 + 0.6·X1 + 0.3·Z0Z1 (E0 = −1.4318). η = 0.1, 40 steps.

| | E after 10 steps |
|---|---|
| vanilla | −0.19 |
| QNG | −1.42 |

At t0 = t1 = 0 the state after the CNOT is \|00⟩, so the RZs do nothing and g has two zero rows (singular). Near there (t0 = t1 = 0.01) its smallest eigenvalue is about 10⁻⁵. That is why λ is needed.

## Expected output
```

     ┌─────────┐     ┌─────────┐
q_0: ┤ Ry(0.4) ├──■──┤ Rz(0.5) ├
     ├─────────┤┌─┴─┐├─────────┤
q_1: ┤ Ry(0.3) ├┤ X ├┤ Rz(0.2) ├
     └─────────┘└───┘└─────────┘
H = 0.8 X0 + 0.6 X1 + 0.3 Z0Z1, exact E0 = -1.431782
metric g at the start:
 [[0.25   0.     0.     0.    ]
 [0.     0.25   0.     0.    ]
 [0.     0.     0.0379 0.0362]
 [0.     0.     0.0362 0.0564]]
metric g at t0 = t1 = 0 (singular):
 [[0.25 0.   0.   0.  ]
 [0.   0.25 0.   0.  ]
 [0.   0.   0.   0.  ]
 [0.   0.   0.   0.  ]]
smallest eigenvalue of g at t0 = t1 = 0.01: 9.55e-06
first QNG step there (lr x direction): [ 0.003  0.228 -0.    -0.012]
start            | method  | E after steps 0 / 5 / 10 / 20 / 40
generic          | vanilla | +0.5412 / +0.2233 / -0.1935 / -1.0798 / -1.4210
generic          | qng     | +0.5412 / -0.9792 / -1.4220 / -1.4318 / -1.4318
t0=t1=0.01       | vanilla | +0.3059 / +0.0999 / -0.2136 / -1.0071 / -1.4154
t0=t1=0.01       | qng     | +0.3059 / -0.9408 / -1.4192 / -1.4318 / -1.4318

```

## Run it
```
python levels/L6_variational_hybrid/L6_07_quantum_natural_gradient/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Metric | by hand from statevectors | by hand + `qml.metric_tensor(…, approx=None)` as a check | by hand |
| Built-in QNG | none | `qml.QNGOptimizer` (not used) | none |
| Note | | the built-in metric needs one spare wire (`aux_wire`) | |

## Buggy variant
`buggy/*_metric_not_regularised.py`: the QNG step solves g·x = ∇E with no λ.

| Test | Catches the bug? |
|---|---|
| generic start: reaches E0 | **no** (a little slower early on, same end point) |
| near-singular start: still reaches E0 after 40 steps | **no**: the angles wrap around |
| size of the first step near t0 = t1 = 0.01 | **yes**: jumps by more than 4 rad instead of under 0.5 |
| E after 5 steps near singular | **yes**: about 0.4 worse |

**Testing lesson:** an optimiser that "gets there in the end" can hide unstable steps. Test near singular points and check the step size, not only the final value.

## Exercise
Set λ = 0.1 and then λ = 1. How does the QNG curve change? What does QNG turn into when λ is very large?

## What I learned
- Geometry-aware training: rescale the gradient by how much the state changes.
- Bug to watch for: the QNG step solves g·x = ∇E with no λ.
- Testing: an optimiser that "gets there in the end" can hide unstable steps. Test near singular points and check the step size, not only the final value.

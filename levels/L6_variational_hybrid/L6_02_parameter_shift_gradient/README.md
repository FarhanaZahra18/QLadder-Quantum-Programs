# L6-02 · Parameter-shift gradient

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.1 Building blocks |
| Concept | Exact gradients of a circuit from shifted circuit runs |
| Qubits | 1 |
| Prerequisites | L6-01, L3-11 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Circuit RY(a)·RX(b)\|0⟩, observable H = 0.6·Z + 0.8·X:

f(a, b) = ⟨H⟩ = 0.6·cos a·cos b + 0.8·sin a

**Parameter-shift rule** (for gates exp(−iθP/2), such as RX, RY, RZ):

∂f/∂θᵢ = [ f(θ + s·eᵢ) − f(θ − s·eᵢ) ] / (2 sin s),  with s = π/2 the divisor is 2.

| | Parameter shift | Finite difference |
|---|---|---|
| Exact? | **yes**, for any s | no, error depends on h |
| Circuit runs per parameter | 2 | 2 |
| Works on hardware with shot noise | yes (large shift) | badly (tiny h amplifies noise) |

The gradient then drives plain gradient descent (lr 0.4) from (0.4, 1.0) to the ground energy −1. PennyLane's `qml.grad` gives the same numbers.

## Expected output
```

   ┌─────────┐┌──────────┐
q: ┤ Ry(0.3) ├┤ Rx(-0.7) ├
   └─────────┘└──────────┘
H = 0.6 Z + 0.8 X,  f(a, b) = 0.6 cos a cos b + 0.8 sin a
(a, b)          | <H>     | parameter shift      | analytic             | finite difference
(0.3, -0.7)     | +0.6748 | [0.628653 0.369267]  | [0.628653 0.369267]  | [0.628653 0.369267]
(1.2, 0.4)      | +0.9459 | [-0.225193 -0.084665] | [-0.225193 -0.084665] | [-0.225193 -0.084665]
(-2.0, 1.1)     | -0.8407 | [-0.085445  0.222524] | [-0.085445  0.222524] | [-0.085445  0.222524]
(2.6, -2.3)     | +0.7550 | [-0.479431 -0.383392] | [-0.479431 -0.383392] | [-0.479431 -0.383392]
(0.1, 0.05)     | +0.6761 | [ 0.736178 -0.029838] | [ 0.736178 -0.029838] | [ 0.736178 -0.029838]
gradient descent from (0.4, 1.0), lr 0.4: <H> = +0.6101, -0.7996, -0.9300, -0.9946, -1.0000, -1.0000  (steps 0, 5, 10, 20, 40, 60; minimum -1.0)

```

## Run it
```
python levels/L6_variational_hybrid/L6_02_parameter_shift_gradient/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| ⟨H⟩ | `Statevector(qc).expectation_value(op)` | `return qml.expval(H)` | `simulate_expectation_values` |
| Built-in gradient | none in Qiskit core 2.x | `qml.grad(qnode)` (used as a check) | none |

## Buggy variant
`buggy/*_shift_pi_over_4.py`: the shift is π/4 but the divisor stays 2. The divisor should be 2·sin(π/4), so every gradient is **0.707× too small**.

| Test | Catches the bug? |
|---|---|
| gradient = 0 at the minimum and maximum | **no** |
| gradient has the right sign | **no** |
| gradient descent reaches −1 in 60 steps | **no**: just slower |
| gradient value vs analytic / finite difference | **yes**: ratio 0.707 |
| ⟨H⟩ after 10 steps | **yes**: −0.884 instead of −0.930 |

**Testing lesson:** "the optimiser converged" is a weak oracle for a gradient. A wrongly scaled gradient behaves like a smaller learning rate. Check the gradient values directly.

## Exercise
Fix the bug without changing s = π/4: what should the divisor be? Then try s = 0.01. Is it still exact, and what would go wrong with shot noise?

## What I learned
- Exact gradients of a circuit from shifted circuit runs.
- Bug to watch for: the shift is π/4 but the divisor stays 2. The divisor should be 2·sin(π/4), so every gradient is 0.707× too small.
- Testing: "the optimiser converged" is a weak oracle for a gradient. A wrongly scaled gradient behaves like a smaller learning rate. Check the gradient values directly.

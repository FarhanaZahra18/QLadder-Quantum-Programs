# L10-04 · Property-based circuit testing

| | |
|---|---|
| Level | L10 Testing & debugging · 10.1 Checking results |
| Concept | Let Hypothesis draw many random inputs and check properties, instead of a few hand-picked cases |
| Qubits | 2 |
| Prerequisites | L10-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Program under test: RY(θ) on q0, CNOT, RZ(φ) on q1 → cos(θ/2)|00⟩ + e^(iφ) sin(θ/2)|11⟩.

Hypothesis draws 60 pairs θ ∈ [0, 2π], φ ∈ [−π, π] per property (the same pairs on every run):

| Property | Strength |
|---|---|
| norm = 1 | weak: almost any circuit |
| ⟨Z₀Z₁⟩ = +1 | weak |
| P(00) = cos²(θ/2), P(11) = sin²(θ/2) | medium: blind to phases |
| ⟨X₀X₁⟩ = sin θ cos φ | medium: even in φ |
| circuit then its inverse gives \|00⟩ | weak: only self-consistency |
| state equals the formula up to a global phase | strong |

## Expected output
```

     ┌─────────┐                
q_0: ┤ Ry(1.1) ├──■─────────────
     └─────────┘┌─┴─┐┌─────────┐
q_1: ───────────┤ X ├┤ Rz(0.7) ├
                └───┘└─────────┘
norm           holds for 200 of 200 random inputs
zz             holds for 200 of 200 random inputs
probabilities  holds for 200 of 200 random inputs
xx             holds for 200 of 200 random inputs
round_trip     holds for 200 of 200 random inputs
state          holds for 200 of 200 random inputs

```

## Run it
```
pip install hypothesis==6.170.26
python levels/L10_testing_debugging/L10_04_property_based_testing/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Inverse of the program | `qc.inverse()` | `qml.adjoint(program)` | `cirq.inverse(circuit)` |
| State | `Statevector(qc.reverse_bits())` | `qml.state()` | `Simulator().simulate(...)` |

Hypothesis settings: `derandomize=True` (same inputs on every run), `database=None` (no `.hypothesis` folder), `deadline=None`.

## Buggy variant
`buggy/*_phase_sign_flipped.py`: RZ(−φ) instead of RZ(φ).

| Property | Catches the bug? |
|---|---|
| norm, ZZ, probabilities | **no** |
| ⟨XX⟩ | **no**: cos(−φ) = cos φ |
| round trip | **no**: the inverse is of the same wrong circuit |
| full state | **yes**: Hypothesis finds a counterexample at once |

**Testing lesson:** a property that holds for wrong programs too is too weak. Ask what a wrong program would still satisfy, and pin the result exactly at least once, as the state property does.

## Exercise
Write the property ⟨X₀Y₁⟩ = sin θ sin φ. Does it catch the bug on its own? Is there a wrong program it would miss?

## What I learned
- Let Hypothesis draw many random inputs and check properties, instead of a few hand-picked cases.
- Bug to watch for: RZ(−φ) instead of RZ(φ).
- Testing: a property that holds for wrong programs too is too weak. Ask what a wrong program would still satisfy, and pin the result exactly at least once, as the state property does.

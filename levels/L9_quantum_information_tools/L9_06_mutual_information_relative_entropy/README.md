# L9-06 · Mutual information and relative entropy

| | |
|---|---|
| Level | L9 Quantum information tools · 9.2 Entanglement measures |
| Concept | From Shannon to quantum entropies: total correlation between two qubits |
| Qubits | 2 |
| Prerequisites | L9-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
- **Mutual information** I(A:B) = S(A) + S(B) − S(AB), in bits: 0 for product states, at most 2 min(S(A), S(B)).
- **Relative entropy** S(ρ‖σ) = Tr ρ (log₂ ρ − log₂ σ) ≥ 0, and I(A:B) = S(ρ_AB ‖ ρ_A ⊗ ρ_B).
- **Classical MI** of the Z outcomes never exceeds the quantum one.

| State | S(A) | S(B) | S(AB) | I(A:B) | Classical MI (Z) |
|---|---|---|---|---|---|
| pure product | 0 | 0 | 0 | 0 | 0 |
| Bell | 1 | 1 | 0 | 2 | 1 |
| ½(\|00⟩⟨00\| + \|11⟩⟨11\|) | 1 | 1 | 1 | 1 | 1 |
| Bell, depolarising 0.2 on q0 | 1 | 1 | 1.039 | 0.961 | 0.433 |
| mixed product | 0.722 | 0.353 | 1.075 | 0 | 0 |

A Bell state has twice the correlation that Z measurements alone can see.

## Expected output
```

state            S(A)   S(B)  S(AB)  I(A:B)  S(rho||rhoA rhoB)  classical MI
product_pure    0.000  0.000  0.000   0.000              0.000         0.000
bell            1.000  1.000  0.000   2.000              2.000         1.000
classical       1.000  1.000  1.000   1.000              1.000         1.000
noisy_bell      1.000  1.000  1.039   0.961              0.961         0.433
product_mixed   0.722  0.353  1.075   0.000              0.000         0.000
S(noisy_bell || I/4) = 0.9611 = 2 - S(AB) = 0.9611

```

## Run it
```
python levels/L9_quantum_information_tools/L9_06_mutual_information_relative_entropy/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Reduced state | `partial_trace(rho, [other])` | `qml.math.reduce_dm(rho, indices=[k])` | `cirq.partial_trace(rho.reshape(2, 2, 2, 2), [k])` |
| Built-in MI | `mutual_information(rho)`, base 2 | `qml.math.mutual_info(rho, [0], [1], base=2)` (default base e) | none |
| Built-in relative entropy | none | `qml.math.relative_entropy(rho, sigma, base=2)` | none |

## Buggy variant
`buggy/*_sign_error.py`: I(A:B) = S(A) + S(B) **+** S(AB).

| Test | Catches the bug? |
|---|---|
| pure product state (0) and Bell state (2) | **no**: S(AB) = 0 |
| I ≥ 0 | **no** |
| library comparison on pure states | **no** |
| mixed product state should give 0 | **yes**: 2.15 |
| I(A:B) = S(ρ ‖ ρ_A ⊗ ρ_B) | **yes** |
| I ≤ 2 min(S(A), S(B)) | **yes** |

**Testing lesson:** for pure states, S(AB) = 0, so any sign in front of it passes. Test entropy formulas on globally mixed states.

## Exercise
For the classically correlated state, apply H to both qubits and measure again in Z. Predict the classical MI and I(A:B) before you run it.

## What I learned
- From Shannon to quantum entropies: total correlation between two qubits.
- Bug to watch for: I(A:B) = S(A) + S(B) + S(AB).
- Testing: for pure states, S(AB) = 0, so any sign in front of it passes. Test entropy formulas on globally mixed states.

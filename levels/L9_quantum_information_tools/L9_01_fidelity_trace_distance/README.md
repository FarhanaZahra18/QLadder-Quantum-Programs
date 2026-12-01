# L9-01 · Fidelity and trace distance

| | |
|---|---|
| Level | L9 Quantum information tools · 9.1 Comparing states |
| Concept | Two ways to say how close two states are, and how they bound each other |
| Qubits | 2 |
| Prerequisites | L7-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
- **Fidelity** F(ρ, σ) = (Tr √(√ρ σ √ρ))²: 1 for identical states, 0 for orthogonal ones.
- **Trace distance** T(ρ, σ) = ½ Σ |eigenvalues of ρ − σ|: the best chance of telling them apart in one shot is (1 + T)/2.
- For pure states F = |⟨ψ|φ⟩|² and T = √(1 − F). In general 1 − √F ≤ T ≤ √(1 − F).

States come from circuits with depolarising noise:

| Pair | F | T |
|---|---|---|
| two product states | 0.8284 | 0.4142 |
| Bell vs Bell with p = 0.2 on q0 | 0.8 | 0.2 |
| noisy Bell vs I/4 | 0.6964 | 0.55 |
| noisy Bell vs noisy product | 0.6100 | 0.5887 |

Square roots of rank-deficient matrices: eigenvalues below 10⁻¹² are set to 0, or rounding noise adds about 3 × 10⁻⁹.

## Expected output
```

pair                                  F        T   1-sqrt(F) <= T <= sqrt(1-F)
psi1 vs psi2                    0.82841  0.41424   0.0898 <= 0.4142 <= 0.4142
bell vs noisy_bell              0.80000  0.20000   0.1056 <= 0.2000 <= 0.4472
noisy_bell vs mixed             0.69641  0.55000   0.1655 <= 0.5500 <= 0.5510
noisy_bell vs noisy_product     0.61001  0.58867   0.2190 <= 0.5887 <= 0.6245
noisy_product vs mixed          0.67450  0.49667   0.1787 <= 0.4967 <= 0.5705
psi1 vs noisy_product           0.74667  0.25333   0.1359 <= 0.2533 <= 0.5033
psi1         purity 1.0000   F with itself 1.000000
noisy_bell   purity 0.6533   F with itself 1.000000
mixed        purity 0.2500   F with itself 1.000000

```

## Run it
```
python levels/L9_quantum_information_tools/L9_01_fidelity_trace_distance/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Mixed state | `DensityMatrix.evolve(Kraus)` | `default.mixed`, `qml.density_matrix` | `DensityMatrixSimulator` |
| Built-in fidelity | `state_fidelity` | `qml.math.fidelity` | `cirq.fidelity` (warns on singular states) |
| Built-in trace distance | none | `qml.math.trace_distance` | none |

All three built-in fidelities use the squared convention, as here.

## Buggy variant
`buggy/*_fidelity_without_sqrt.py`: the inner square root and the square are dropped, so the code returns Tr(ρσ).

| Test | Catches the bug? |
|---|---|
| any pair where one state is pure | **no**: Tr(ρσ) is then the exact fidelity |
| F(ψ, ψ) = 1 for pure ψ | **no** |
| Fuchs–van de Graaf bounds with a pure state | **no** |
| F(ρ, ρ) = 1 for a mixed ρ | **yes**: gives the purity, e.g. 0.25 for I/4 |
| compare with the library, both states mixed | **yes** |

**Testing lesson:** formulas for mixed states need mixed-state tests. Pure examples alone cannot tell Tr(ρσ) from the fidelity.

## Exercise
Compute T between |0⟩ and |+⟩ by hand. What is the best probability of telling them apart with one measurement?

## What I learned
- Two ways to say how close two states are, and how they bound each other.
- Bug to watch for: the inner square root and the square are dropped, so the code returns Tr(ρσ).
- Testing: formulas for mixed states need mixed-state tests. Pure examples alone cannot tell Tr(ρσ) from the fidelity.

# L6-15 · Time evolution with Trotterisation

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.4 Simulation |
| Concept | Simulate exp(−iHt) for the transverse-field Ising model with a product formula |
| Qubits | 3 |
| Prerequisites | L6-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Transverse-field Ising chain (3 qubits, open ends): **H = −J·(Z0Z1 + Z1Z2) − h·(X0 + X1 + X2)**, J = 1, h = 0.7. Start in \|000⟩, evolve for T = 1.5.

The two parts of H don't commute, so exp(−iHT) can't be applied term by term exactly. **First-order Trotter** (Lie–Trotter) with n steps of dt = T/n:

exp(−iHT) ≈ [ exp(−i·H_ZZ·dt) · exp(−i·H_X·dt) ]ⁿ

| Piece | Gate |
|---|---|
| exp(+i·J·dt·ZᵢZⱼ) | RZZ(−2J·dt) on each bond |
| exp(+i·h·dt·Xᵢ) | RX(−2h·dt) on each qubit |

| Error | Falls like |
|---|---|
| state (distance from the exact state) | 1/n |
| infidelity 1 − F | 1/n²: doubling n makes it about 4× smaller |

The exact state comes from diagonalising the 8 × 8 matrix H.

## Expected output
```

                ┌───────────┐                        ┌───────────┐             
q_0: ─■─────────┤ Rx(-1.05) ├──────────────■─────────┤ Rx(-1.05) ├─────────────
      │ZZ(-1.5) └───────────┘┌───────────┐ │ZZ(-1.5) └───────────┘┌───────────┐
q_1: ─■───────────■──────────┤ Rx(-1.05) ├─■───────────■──────────┤ Rx(-1.05) ├
                  │ZZ(-1.5)  ├───────────┤             │ZZ(-1.5)  ├───────────┤
q_2: ─────────────■──────────┤ Rx(-1.05) ├─────────────■──────────┤ Rx(-1.05) ├
                             └───────────┘                        └───────────┘
T = 1.5, J = 1.0, h = 0.7 | exact <Z0>(T) = +0.27086
steps n | infidelity 1 - F | (1 - F) x n^2 | <Z0>     | error in <Z0>
      1 | 8.00e-01          | 0.800         | -0.50485 | 7.76e-01
      2 | 3.34e-01          | 1.335         | +0.19435 | 7.65e-02
      4 | 6.56e-02          | 1.050         | +0.25166 | 1.92e-02
      8 | 1.47e-02          | 0.940         | +0.26612 | 4.74e-03
     16 | 3.51e-03          | 0.898         | +0.26968 | 1.18e-03
     32 | 8.59e-04          | 0.879         | +0.27057 | 2.95e-04

```

## Run it
```
python levels/L6_variational_hybrid/L6_15_trotterisation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| exp(−iθ/2·ZZ) | `qc.rzz(θ, i, j)` | `qml.IsingZZ(θ, wires=[i, j])` | `cirq.ZZPowGate(exponent=θ/π, global_shift=−0.5)` |
| Built-in Trotter | `PauliEvolutionGate` + `LieTrotter` (not used) | `qml.TrotterProduct` (not used) | none |

## Buggy variant
`buggy/*_step_not_divided.py`: each step uses dt = T instead of T/n, so n steps evolve for n·T.

| Test | Catches the bug? |
|---|---|
| n = 1 | **no**: identical circuit |
| h = 0 (\|000⟩ is an eigenstate) | **no**: right for every n |
| error falls as n grows | **yes**: 1 − F stays between 0.67 and 0.97 for every n |

**Testing lesson:** the simplest settings (one step, a trivial Hamiltonian) are exactly the ones where this kind of bug disappears. Test a convergence trend against an exact answer.

## Exercise
Change the step to the second-order (symmetric) formula: half an X step, a ZZ step, half an X step. Predict first: how much smaller does 1 − F get when n doubles?

## What I learned
- Simulate exp(−iHt) for the transverse-field Ising model with a product formula.
- Bug to watch for: each step uses dt = T instead of T/n, so n steps evolve for n·T.
- Testing: the simplest settings (one step, a trivial Hamiltonian) are exactly the ones where this kind of bug disappears. Test a convergence trend against an exact answer.

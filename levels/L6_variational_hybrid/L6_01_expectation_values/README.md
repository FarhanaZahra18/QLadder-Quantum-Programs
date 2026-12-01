# L6-01 · Expectation values

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.1 Building blocks |
| Concept | Measure ⟨H⟩ for a sum of Pauli terms: exactly and from measurements |
| Qubits | 2 |
| Prerequisites | L1-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
State: RY(a) on q0, RX(b) on q1, CNOT(q0 → q1), RY(c) on q0.

Observable: **H = 0.5·ZZ − 0.8·XI + 0.3·IY + 0.2·YX** (label character k acts on qubit k), so ⟨H⟩ = Σ cₖ⟨Pₖ⟩.

| Way | How |
|---|---|
| Exact | from the statevector: Estimator / `qml.expval` / Cirq expectation values |
| Measured | per term: rotate each qubit to the Z basis, measure, average the parity (−1)^(sum of bits) |
| With shots | same as measured, 4000 seeded shots (same data in every framework) |

| To measure | Rotation before measuring |
|---|---|
| Z | nothing |
| X | H |
| Y | S† then H |

This is the building block of every variational algorithm (L6-04 onwards): the optimiser only ever sees ⟨H⟩.

## Expected output
```

     ┌─────────┐      ┌─────────┐
q_0: ┤ Ry(1.2) ├───■──┤ Ry(0.5) ├
     ├─────────┴┐┌─┴─┐└─────────┘
q_1: ┤ Rx(-0.9) ├┤ X ├───────────
     └──────────┘└───┘           
H = 0.5*ZZ + -0.8*XI + 0.3*IY + 0.2*YX   (labels q0 first)
Qiskit SparsePauliOp (little-endian labels): ['ZZ', 'IX', 'YI', 'XY']
params (a, b, c)        | exact <H> | measured <H> | 4000 shots | classical
(0.7, 0.0, 0.4)         | +0.2223   | +0.2223      | +0.2221    | +0.2223
(1.9, 0.0, -1.1)        | -0.0037   | -0.0037      | -0.0061    | -0.0037
(1.571, 0.0, 1.047)     | +0.2500   | +0.2500      | +0.2590    | +0.2500
(0.7, 0.4, 0.3)         | +0.1698   | +0.1698      | +0.1737    | +0.1698
(1.2, -0.9, 0.5)        | +0.2189   | +0.2189      | +0.2371    | +0.2189
(2.5, 1.3, -0.8)        | -0.1350   | -0.1350      | -0.1308    | -0.1350
per term at (1.2, -0.9, 0.5) : {'ZZ': 0.5455, 'XI': 0.1737, 'IY': 0.2838, 'YX': 0.0}

```

## Run it
```
python levels/L6_variational_hybrid/L6_01_expectation_values/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Observable | `SparsePauliOp`, labels **reversed** (rightmost = q0) | `qml.Hamiltonian(coeffs, ops)` | `cirq.PauliSum` |
| Exact ⟨H⟩ | `StatevectorEstimator().run([(qc, op)])` | `return qml.expval(H)` | `Simulator().simulate_expectation_values(c, [H])` |
| S† | `qc.sdg(q)` | `qml.adjoint(qml.S)(wires=q)` | `cirq.S(q) ** -1` |

## Buggy variant
`buggy/*_y_basis_sign_flipped.py`: the Y-basis rotation uses S instead of S†, so every measured Y factor has the wrong sign (it measures −Y).

| Test | Catches the bug? |
|---|---|
| exact path (Estimator / expval) | **no**: that path is still correct |
| measured ⟨H⟩ for real states (b = 0) | **no**: every term with an odd number of Y's is 0 |
| measured ⟨H⟩ for complex states (b ≠ 0) | **yes**: off by up to 0.46 |
| single term ⟨IY⟩ vs classical | **yes**: opposite sign |

**Testing lesson:** real-amplitude test states can't see sign bugs in Y measurements. Include states with complex amplitudes (an RX or a phase gate).

## Exercise
Set b = 0 and predict ⟨IY⟩ and ⟨YX⟩ before running. Then add a term 0.4·YY: is it also 0 for real states? Why or why not?

## What I learned
- Measure ⟨H⟩ for a sum of Pauli terms: exactly and from measurements.
- Bug to watch for: the Y-basis rotation uses S instead of S†, so every measured Y factor has the wrong sign (it measures −Y).
- Testing: real-amplitude test states can't see sign bugs in Y measurements. Include states with complex amplitudes (an RX or a phase gate).

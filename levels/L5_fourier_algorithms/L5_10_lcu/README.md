# L5-10 · Linear combination of unitaries (LCU)

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.3 Linear systems |
| Concept | Prepare–select–unprepare: apply a non-unitary M = Σ aᵢUᵢ |
| Qubits | 3 (2 index + 1 system) |
| Prerequisites | L3-10, L3-07 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Applies the **non-unitary** matrix

M = 1.0·I + 0.6·X + 0.3·Y + 0.1·Z,  λ = Σ aᵢ = 2.0

to one qubit, using a 2-qubit index register.

| Step | What happens |
|---|---|
| PREPARE | \|00⟩ → Σ √(aᵢ/λ) \|i⟩ (RY tree, as in L3-10) |
| SELECT | index i applies Uᵢ ∈ {I, X, Y, Z} to the system |
| UNPREPARE | PREPARE† |
| Post-select index = 00 | system holds M\|ψ⟩, normalised |

The circuit's top-left 2×2 block is **M/λ**: a *block encoding* of M. This is the building block for L5-11 (QSVT).

| | Value |
|---|---|
| Success probability | ‖M\|ψ⟩‖² / λ² (0.415 for \|ψ⟩ = \|0⟩) |
| Why √aᵢ | the coefficient picks up √aᵢ twice: once in PREPARE, once in UNPREPARE |

## Expected output
```

     ┌────────────┐                          ░               ░                            ┌─────────────┐
q_0: ┤ Ry(0.9273) ├──────o────────────■──────░───o────■───■──░──────■─────────────o───────┤ Ry(-0.9273) ├
     └────────────┘┌─────┴──────┐┌────┴────┐ ░   │    │   │  ░ ┌────┴─────┐┌──────┴──────┐└─────────────┘
q_1: ──────────────┤ Ry(1.3181) ├┤ Ry(π/3) ├─░───■────o───■──░─┤ Ry(-π/3) ├┤ Ry(-1.3181) ├───────────────
                   └────────────┘└─────────┘ ░ ┌─┴─┐┌─┴─┐ │  ░ └──────────┘└─────────────┘               
q_2: ────────────────────────────────────────░─┤ X ├┤ Y ├─■──░───────────────────────────────────────────
                                             ░ └───┘└───┘    ░                                           
M = 1.0 I + 0.6 X + 0.3 Y + 0.1 Z,  lambda = 2.0
lambda x block of the circuit:
 [[1.1+0.j  0.6-0.3j]
 [0.6+0.3j 0.9+0.j ]]
M classically:
 [[1.1+0.j  0.6-0.3j]
 [0.6+0.3j 0.9+0.j ]]
input (theta, phi) | P(index 00) | classical P | fidelity with M psi
(+0.000, +0.000)    | 0.4150      | 0.4150      | 1.000000
(+3.142, +0.000)    | 0.3150      | 0.3150      | 1.000000
(+1.571, +0.000)    | 0.6650      | 0.6650      | 1.000000
(+1.571, +1.571)    | 0.5150      | 0.5150      | 1.000000
(+1.000, +0.400)    | 0.6737      | 0.6737      | 1.000000
(+2.200, -1.300)    | 0.2836      | 0.2836      | 1.000000

```

## Run it
```
python levels/L5_fourier_algorithms/L5_10_lcu/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| SELECT term | `XGate().control(2, ctrl_state=…)`, bits **reversed** | `qml.ctrl(qml.PauliX(2), control=[0, 1], control_values=…)` | `cirq.X(s).controlled_by(a0, a1, control_values=…)` |
| UNPREPARE | `prep.inverse()` | `qml.adjoint(prepare)(alphas)` | `cirq.inverse(ops)` |
| Read the block | `Operator(qc).reverse_qargs()` | `qml.matrix(lcu, wire_order=…)` | `cirq.unitary(circuit)` |
| Built-in | none used | `qml.PrepSelPrep` exists (not used here) | none |

## Buggy variant
`buggy/*_coefficients_not_square_rooted.py`: PREPARE loads amplitudes ∝ aᵢ instead of √aᵢ. The circuit then encodes Σ aᵢ²Uᵢ / Σ aⱼ², not M/λ.

| Test | Catches the bug? |
|---|---|
| equal coefficients (0.5, 0.5, 0.5, 0.5) | **no**: identical |
| a single term (e.g. only X) | **no**: identical |
| fidelity > 0.9 on 6 inputs | **no**: lowest is about 0.91 |
| block = M for unequal coefficients | **yes** |
| success probability for \|0⟩ | **yes**: 0.543 instead of 0.415 |
| fidelity = 1 exactly | **yes** |

**Testing lesson:** symmetric test data (equal weights, one term) hides weighting bugs, and a loose fidelity threshold hides small errors. Use unequal coefficients and exact checks.

## Exercise
Make the Z coefficient negative (M = 1.0·I + 0.6·X + 0.3·Y − 0.1·Z). PREPARE needs aᵢ ≥ 0: where can the minus sign go instead? What is λ now?

## What I learned
- Prepare–select–unprepare: apply a non-unitary M = Σ aᵢUᵢ.
- Bug to watch for: PREPARE loads amplitudes ∝ aᵢ instead of √aᵢ. The circuit then encodes Σ aᵢ²Uᵢ / Σ aⱼ², not M/λ.
- Testing: symmetric test data (equal weights, one term) hides weighting bugs, and a loose fidelity threshold hides small errors. Use unequal coefficients and exact checks.

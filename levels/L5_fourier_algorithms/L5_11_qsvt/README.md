# L5-11 · Block encoding and QSVT

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.3 Linear systems |
| Concept | Polynomials of a block-encoded matrix; qubitization gives Chebyshev polynomials |
| Qubits | 3 (2 index + 1 system) |
| Prerequisites | L5-10 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Start from the L5-10 block encoding **U** of H = M/2 (top-left block = H, eigenvalues 0.161 and 0.839). U is Hermitian and U² = I.

**QSVT:** interleave d calls to U with d + 1 projector phases

Π_φ = exp(iφ(2Π − I)),  Π = \|00⟩⟨00\| on the index register,

U_Φ = Π_φ0 · U · Π_φ1 · U ⋯ U · Π_φd.

The top-left block of U_Φ is a degree-d polynomial **P(H)**, applied to each eigenvalue of H separately (Jordan's lemma). P is the same as single-qubit QSP with those phases (`common.qsp_poly`).

| Phases | Block |
|---|---|
| (0, 0) | H |
| (φ, −φ), any φ | H |
| all π/2 (qubitization) | i^(d+1) · T_d(H), Chebyshev polynomial |
| general | P(H) from single-qubit QSP |

Π_φ from gates: X X · controlled-phase(2φ) · X X · global phase −φ. The global phase is not optional: the block is compared exactly.

## Expected output
```

global phase: 5.2832
     ┌───┐       ┌───┐┌────────────┐                                                                 ┌─────────────┐┌───┐       ┌───┐
q_0: ┤ X ├─■─────┤ X ├┤ Ry(0.9273) ├──────o────────────■───────o────■───■──────■─────────────o───────┤ Ry(-0.9273) ├┤ X ├─■─────┤ X ├
     ├───┤ │P(1) ├───┤└────────────┘┌─────┴──────┐┌────┴────┐  │    │   │ ┌────┴─────┐┌──────┴──────┐└────┬───┬────┘└───┘ │P(1) ├───┤
q_1: ┤ X ├─■─────┤ X ├──────────────┤ Ry(1.3181) ├┤ Ry(π/3) ├──■────o───■─┤ Ry(-π/3) ├┤ Ry(-1.3181) ├─────┤ X ├───────────■─────┤ X ├
     └───┘       └───┘              └────────────┘└─────────┘┌─┴─┐┌─┴─┐ │ └──────────┘└─────────────┘     └───┘                 └───┘
q_2: ────────────────────────────────────────────────────────┤ X ├┤ Y ├─■────────────────────────────────────────────────────────────
                                                             └───┘└───┘                                                              
H = M / 2, eigenvalues [0.1609 0.8391] | block of U equals H: True
d | all phases pi/2: max |block - i^(d+1) T_d(H)|
1 | 2.18e-16
2 | 2.22e-16
3 | 2.48e-16
4 | 4.97e-16
phases                         | max |QSVT block - QSP prediction|
[0.5 0.5]                      | 2.24e-16
[ 0.3 -0.7  1.1  0.2]          | 2.19e-16
[ 0.785  0.1   -0.4    0.9    0.785] | 3.24e-16
[ 1.2  0.  -0.3  0.6  0.  -1. ] | 4.13e-16

```

## Run it
```
python levels/L5_fourier_algorithms/L5_11_qsvt/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Controlled phase | `qc.cp(2φ, a0, a1)` | `qml.ControlledPhaseShift(2φ, wires=…)` | `cirq.CZ(a0, a1) ** (2φ/π)` |
| Global phase e^{−iφ} | `qc.global_phase -= φ` | `qml.GlobalPhase(φ)` (means e^{−iφ}) | `cirq.global_phase_operation(e^{−iφ})` |
| Built-in | none used | `qml.qsvt` exists, own phase convention (not used) | none |

## Buggy variant
`buggy/*_phase_sign_flipped.py`: each projector phase is applied as exp(−iφ(2Π − I)). The block becomes P(H) with every eigenvalue's value **complex-conjugated**.

| Test | Catches the bug? |
|---|---|
| block encoding alone, (0, 0) phases | **no** |
| Chebyshev, all phases π/2, odd d | **no**: identical |
| Chebyshev, even d | only an overall sign (a "global phase" check misses it) |
| success probability ‖P(H)ψ‖², 5 states × 4 phase sets | **no**: \|P\| is unchanged |
| exact block vs single-qubit QSP, general phases | **yes** |

**Testing lesson:** probabilities and "up to a global phase" checks can't see a conjugated phase. Test the exact block with **asymmetric, general** phases, not only special ones like all-π/2.

## Exercise
Show that phases (φ, −φ) give P(H) = H for every φ. Then predict the block for phases (π/2, 0, π/2) with `common.qsp_poly` before running it.

## What I learned
- Polynomials of a block-encoded matrix; qubitization gives Chebyshev polynomials.
- Bug to watch for: each projector phase is applied as exp(−iφ(2Π − I)). The block becomes P(H) with every eigenvalue's value complex-conjugated.
- Testing: probabilities and "up to a global phase" checks can't see a conjugated phase. Test the exact block with asymmetric, general phases, not only special ones like all-π/2.

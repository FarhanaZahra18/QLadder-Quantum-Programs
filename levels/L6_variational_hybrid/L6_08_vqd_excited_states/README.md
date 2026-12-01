# L6-08 · Excited states with VQD

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.2 Optimisation |
| Concept | Beyond the ground state: penalise overlap with the states already found |
| Qubits | 2 |
| Prerequisites | L6-04 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
VQE (L6-04) finds only the ground state. **Variational quantum deflation** finds the levels one at a time:

level k:  minimise  ⟨ψ(t)\|H\|ψ(t)⟩ + β·Σⱼ₍<k₎ \|⟨ψⱼ\|ψ(t)⟩\|²

The penalty pushes each new state away from every state already found.

| | Value |
|---|---|
| H | 0.8·X0 + 0.6·X1 + 0.3·Z0Z1 + 0.4·Z0 |
| Exact spectrum | −1.5329, −0.3875, +0.3875, +1.5329 |
| Ansatz | RY·RY, then 2 × [CNOT, RY·RY], 6 parameters |
| β | 3.0 (must be larger than the energy gaps it has to jump) |
| Optimiser | parameter-shift gradient descent, lr 0.3, 80 steps per level |

The penalty is the expectation value of the projector \|ψⱼ⟩⟨ψⱼ\|, so the parameter-shift rule works on it too. Overlaps come from statevector inner products here; on hardware you would use a swap test or a compute-uncompute circuit.

## Expected output
```

     ┌─────────┐     ┌─────────┐     ┌─────────┐
q_0: ┤ Ry(0.1) ├──■──┤ Ry(0.3) ├──■──┤ Ry(0.5) ├
     ├─────────┤┌─┴─┐├─────────┤┌─┴─┐├─────────┤
q_1: ┤ Ry(0.2) ├┤ X ├┤ Ry(0.4) ├┤ X ├┤ Ry(0.6) ├
     └─────────┘└───┘└─────────┘└───┘└─────────┘
level | VQD energy | exact    | max overlap with lower levels
  0   | -1.53291   | -1.53291 | 0.00e+00
  1   | -0.38753   | -0.38753 | 3.78e-11
  2   | +0.38753   | +0.38753 | 7.21e-10
exact spectrum: [-1.53291 -0.38753  0.38753  1.53291]

```

## Run it
```
python levels/L6_variational_hybrid/L6_08_vqd_excited_states/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Energy and state from one simulation | `Statevector` → `.expectation_value(H)` and `.data` | `qml.state()` + `qml.matrix(H)` | `final_state_vector` + `PauliSum.expectation_from_state_vector` |
| Built-in VQD | `qiskit_algorithms.VQD` (separate package, not used) | none | none |

## Buggy variant
`buggy/*_missing_overlap_penalty.py`: the penalty is dropped, so every "excited" level is just VQE again from a different start.

| Test | Catches the bug? |
|---|---|
| every energy ≥ E0 (variational bound) | **no** |
| every energy is an eigenvalue of H | **no**: it's E0 three times |
| E1 = −0.3875 | **yes**: gives −1.5329 |
| levels are orthogonal | **yes**: overlap ≈ 1 |

**Testing lesson:** "the answer is a valid eigenvalue" is a weak oracle: E0 is one too. Check that the levels are different and orthogonal.

## Exercise
Set β = 2.0. Predict first: which level goes wrong, and why? (Hint: compare β with E2 − E0.)

## What I learned
- Beyond the ground state: penalise overlap with the states already found.
- Bug to watch for: the penalty is dropped, so every "excited" level is just VQE again from a different start.
- Testing: "the answer is a valid eigenvalue" is a weak oracle: E0 is one too. Check that the levels are different and orthogonal.

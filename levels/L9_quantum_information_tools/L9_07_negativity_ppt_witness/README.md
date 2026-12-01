# L9-07 · Negativity, PPT test, entanglement witness

| | |
|---|---|
| Level | L9 Quantum information tools · 9.2 Entanglement measures |
| Concept | Detect entanglement in mixed states: a full test (PPT) and a cheap one (witness) |
| Qubits | 2 |
| Prerequisites | L9-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
- **PPT test:** transpose qubit B only. A negative eigenvalue proves entanglement; for two qubits no negative eigenvalue means separable.
- **Negativity:** the sum of those negative eigenvalues' sizes. 0.5 for a Bell state; λ₁λ₂ for a pure state.
- **Witness** W = I/2 − |Φ⁺⟩⟨Φ⁺|: ⟨W⟩ = (1 − ⟨XX⟩ + ⟨YY⟩ − ⟨ZZ⟩)/4 needs only three correlators. ⟨W⟩ < 0 proves entanglement; ⟨W⟩ ≥ 0 proves nothing.

Bell state with depolarising noise p on q0 (a Werner state):

| p | PPT | Negativity | ⟨W⟩ |
|---|---|---|---|
| 0 | no | 0.5 | −0.5 |
| 0.2 | no | 0.3 | −0.3 |
| 0.45 | no | 0.05 | −0.05 |
| 0.5 | yes | 0 | 0 |
| 0.75 | yes | 0 | +0.25 |

Entangled exactly for p < 0.5. The witness misses |Ψ⁻⟩ (⟨W⟩ = +0.5), which PPT catches (N = 0.5).

## Expected output
```

state            PPT  negativity  log2 neg      <W>  witness says
bell           False      0.5000    1.0000  -0.5000  entangled
psi_minus      False      0.5000    1.0000  +0.5000  no conclusion
partial        False      0.4207    0.8809  -0.4207  entangled
product         True      0.0000    0.0000  +0.0306  no conclusion
werner_0.0     False      0.5000    1.0000  -0.5000  entangled
werner_0.2     False      0.3000    0.6781  -0.3000  entangled
werner_0.45    False      0.0500    0.1375  -0.0500  entangled
werner_0.5      True      0.0000    0.0000  +0.0000  no conclusion
werner_0.6      True      0.0000    0.0000  +0.1000  no conclusion
werner_0.75     True      0.0000    0.0000  +0.2500  no conclusion

```

## Run it
```
python levels/L9_quantum_information_tools/L9_07_negativity_ppt_witness/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Density matrix | `DensityMatrix.evolve(Kraus)` | `default.mixed`, `qml.density_matrix` | `DensityMatrixSimulator` |
| Correlators | `rho.expectation_value(SparsePauliOp("XX"))` | `qml.expval(X(0) @ X(1))` | `PauliString.expectation_from_density_matrix` |
| Partial transpose | `reshape(2, 2, 2, 2).transpose(0, 3, 2, 1)` | same | same |

## Buggy variant
`buggy/*_full_transpose.py`: the axes of both qubits are swapped, which is the full transpose. It has the same eigenvalues as ρ.

| Test | Catches the bug? |
|---|---|
| separable states are PPT, N = 0 | **no** |
| trace 1, Hermitian | **no** |
| witness values | **no**: no transpose involved |
| any entangled state | **yes**: wrongly called PPT |
| Bell negativity 0.5 | **yes**: 0 |
| witness < 0 but PPT says separable | **yes**: a contradiction |

**Testing lesson:** a full transpose looks like a valid state, so validity checks pass. Test the PPT code on a known entangled state, and cross-check it with an independent detector.

## Exercise
Find a witness that detects |Ψ⁻⟩. Which three correlators does it need, and with which signs?

## What I learned
- Detect entanglement in mixed states: a full test (PPT) and a cheap one (witness).
- Bug to watch for: the axes of both qubits are swapped, which is the full transpose.
- Testing: a full transpose looks like a valid state, so validity checks pass. Test the PPT code on a known entangled state, and cross-check it with an independent detector.

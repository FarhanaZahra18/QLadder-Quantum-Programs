# L3-03 · Uncomputation

| | |
|---|---|
| Level | L3 Circuit techniques · 3.1 Core tricks |
| Concept | Undo scratch work so the ancilla returns to \|0⟩ |
| Qubits | 4 (2 inputs, 1 ancilla, 1 output) |
| Prerequisites | L2-05, L2-11 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Quantum programs often need a scratch qubit (**ancilla**). The pattern is **compute → copy → uncompute**:

| Step | Gate | Effect |
|---|---|---|
| 1. compute | Toffoli(q0, q1 → q2) | ancilla = x0 AND x1 |
| 2. copy | CNOT(q2 → q3) | output = x0 AND x1 |
| 3. uncompute | Toffoli(q0, q1 → q2) again | ancilla back to \|0⟩ |

Toffoli is its own inverse, so step 3 undoes step 1.

**Why bother?** Without step 3 the output is *still correct*. But the ancilla keeps a copy of the answer, and on superposition inputs that copy is **entangled** with the inputs. The kept qubits become mixed (purity < 1), and later interference breaks. Grover (L4) and phase estimation (L5) depend on clean ancillas.

| Input | With uncompute: purity | Without: purity |
|---|---|---|
| any basis input (00, 11, …) | 1.000 | 1.000 (ancilla holds garbage, but no entanglement) |
| \|+⟩\|+⟩ | 1.000 | **0.625** |
| \|1⟩\|+⟩ | 1.000 | **0.500** |

Purity Tr(ρ²) = 1 means a pure state, as in L2-11 (partial trace).

## Expected output
```

     ┌───┐ ░                
q_0: ┤ H ├─░───■─────────■──
     ├───┤ ░   │         │  
q_1: ┤ H ├─░───■─────────■──
     └───┘ ░ ┌─┴─┐     ┌─┴─┐
q_2: ──────░─┤ X ├──■──┤ X ├
           ░ └───┘┌─┴─┐└───┘
q_3: ──────░──────┤ X ├─────
           ░      └───┘     
input | uncompute | output P(1) | ancilla P(1) | purity kept
   00 |      True |        0.00 |         0.00 | 1.000
   00 |     False |        0.00 |         0.00 | 1.000
   01 |      True |        0.00 |         0.00 | 1.000
   01 |     False |        0.00 |         0.00 | 1.000
   10 |      True |        0.00 |         0.00 | 1.000
   10 |     False |        0.00 |         0.00 | 1.000
   11 |      True |        1.00 |         0.00 | 1.000
   11 |     False |        1.00 |         1.00 | 1.000
   ++ |      True |        0.25 |         0.00 | 1.000
   ++ |     False |        0.25 |         0.25 | 0.625
   1+ |      True |        0.50 |         0.00 | 1.000
   1+ |     False |        0.50 |         0.50 | 0.500

```

## Run it
```
python levels/L3_circuit_techniques/L3_03_uncomputation/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Toffoli | `qc.ccx(0, 1, 2)` | `qml.Toffoli(wires=[0, 1, 2])` | `cirq.TOFFOLI(q0, q1, q2)` |
| Drop the ancilla | `partial_trace(sv, [2])`: qubits to **remove** | `qml.density_matrix(wires=[0, 1, 3])`: wires to **keep** | `density_matrix_from_state_vector(sv, indices=[0, 1, 3])`: **keep** |

## Buggy variant
`buggy/*_missing_uncompute.py`: the uncompute Toffoli is forgotten.

| Test | Catches the bug? |
|---|---|
| output value, all 4 basis inputs | no (weak oracle) |
| ancilla = 0 on inputs 00, 01, 10 | no |
| ancilla = 0 on input 11 | **yes** |
| purity on a superposition input | **yes** |

**Testing lesson:** checking only the output can never catch this bug. A test must also check that the scratch qubits come back clean.

## Exercise
Compute x0 AND (NOT x1) instead. Which extra gates go in the compute step, and in what order must the uncompute step undo them?

## What I learned
- Undo scratch work so the ancilla returns to |0⟩.
- Bug to watch for: the uncompute Toffoli is forgotten.
- Testing: checking only the output can never catch this bug. A test must also check that the scratch qubits come back clean.

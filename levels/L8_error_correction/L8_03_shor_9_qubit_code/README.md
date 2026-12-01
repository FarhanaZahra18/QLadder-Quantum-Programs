# L8-03 · Shor 9-qubit code

| | |
|---|---|
| Level | L8 Error correction · 8.2 Larger codes |
| Concept | Nest the phase-flip and bit-flip codes to correct any single-qubit error |
| Qubits | 9 |
| Prerequisites | L8-01, L8-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Layer | Qubits | Protects against | Encode | Decode (majority vote) |
|---|---|---|---|---|
| Outer: phase-flip code | blocks q0, q3, q6 | one Z | CNOT q0→q3, q0→q6, H on q0, q3, q6 | H, CNOTs, Toffoli(q3, q6 → q0) |
| Inner: bit-flip code | inside each block (q0 q1 q2, …) | one X per block | CNOT q_b→q_b+1, q_b+2 | CNOTs, Toffoli(q_b+1, q_b+2 → q_b) |

Encode outer then inner; decode in the opposite order. Y = iXZ is an X and a Z together, so it is corrected too. Any single-qubit unitary is a combination of I, X, Y and Z, so it is corrected as well: discretisation of errors. Here the majority votes are Toffoli gates, so no ancillas or measurements are needed.

| Errors | Result |
|---|---|
| none | recovered, all 4 states |
| X, Y, Z or a random unitary on any one of the 9 qubits | recovered, all 4 states |
| X on q0 and Z on q4 | recovered |
| X on q0 and q1 (same block) | fails: acts as a logical Z, visible for \|+⟩ |
| Z on q0 and q3 (two blocks) | fails: acts as a logical X, visible for \|0⟩ |

## Expected output
```

     ┌─────────┐          ┌───┐           ░       ░           ┌───┐┌───┐          ┌───┐┌──────────┐
q_0: ┤ Ry(1.2) ├──■────■──┤ H ├──■────■───░───────░───■────■──┤ X ├┤ H ├──■────■──┤ X ├┤ Ry(-1.2) ├
     └─────────┘  │    │  └───┘┌─┴─┐  │   ░       ░ ┌─┴─┐  │  └─┬─┘└───┘  │    │  └─┬─┘└──────────┘
q_1: ─────────────┼────┼───────┤ X ├──┼───░───────░─┤ X ├──┼────■─────────┼────┼────┼──────────────
                  │    │       └───┘┌─┴─┐ ░       ░ └───┘┌─┴─┐  │         │    │    │              
q_2: ─────────────┼────┼────────────┤ X ├─░───────░──────┤ X ├──■─────────┼────┼────┼──────────────
                ┌─┴─┐  │  ┌───┐     └───┘ ░       ░      └───┘┌───┐┌───┐┌─┴─┐  │    │              
q_3: ───────────┤ X ├──┼──┤ H ├──■────■───░───────░───■────■──┤ X ├┤ H ├┤ X ├──┼────■──────────────
                └───┘  │  └───┘┌─┴─┐  │   ░ ┌───┐ ░ ┌─┴─┐  │  └─┬─┘└───┘└───┘  │    │              
q_4: ──────────────────┼───────┤ X ├──┼───░─┤ Y ├─░─┤ X ├──┼────■──────────────┼────┼──────────────
                       │       └───┘┌─┴─┐ ░ └───┘ ░ └───┘┌─┴─┐  │              │    │              
q_5: ──────────────────┼────────────┤ X ├─░───────░──────┤ X ├──■──────────────┼────┼──────────────
                     ┌─┴─┐┌───┐     └───┘ ░       ░      └───┘┌───┐┌───┐     ┌─┴─┐  │              
q_6: ────────────────┤ X ├┤ H ├──■────■───░───────░───■────■──┤ X ├┤ H ├─────┤ X ├──■──────────────
                     └───┘└───┘┌─┴─┐  │   ░       ░ ┌─┴─┐  │  └─┬─┘└───┘     └───┘                 
q_7: ──────────────────────────┤ X ├──┼───░───────░─┤ X ├──┼────■──────────────────────────────────
                               └───┘┌─┴─┐ ░       ░ └───┘┌─┴─┐  │                                  
q_8: ───────────────────────────────┤ X ├─░───────░──────┤ X ├──■──────────────────────────────────
                                    └───┘ ░       ░      └───┘                                     
no error: [1.0, 1.0, 1.0, 1.0]
error x on any of the 9 qubits, any of 4 states: worst recovery 1.000000
error y on any of the 9 qubits, any of 4 states: worst recovery 1.000000
error z on any of the 9 qubits, any of 4 states: worst recovery 1.000000
error u on any of the 9 qubits, any of 4 states: worst recovery 1.000000
two X errors in one block (q0, q1), logical |+>: 0.0 <- fails: acts as a logical Z
two Z errors in two blocks (q0, q3), logical |0>: 0.0 <- fails: acts as a logical X
X on q0 plus Z on q4 (different kinds), theta = 1.2: 1.0 <- corrected

```

## Run it
```
python levels/L8_error_correction/L8_03_shor_9_qubit_code/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Toffoli | `qc.ccx(c1, c2, t)` | `qml.Toffoli(wires=[c1, c2, t])` | `cirq.TOFFOLI(c1, c2, t)` |
| Arbitrary error | `UnitaryGate(u)` | `qml.QubitUnitary(u, wires=q)` | `cirq.MatrixGate(u)` |

## Buggy variant
`buggy/*_code_order_swapped.py`: `ORDER = ("inner", "outer")`, so the codes are nested the wrong way round (and undone in the matching wrong order).

| Test | Catches the bug? |
|---|---|
| no error | **no**: encode and decode still cancel exactly |
| any single error, logical \|0⟩ | **no** |
| any single error on q4, q5, q7 or q8 | **no** |
| X on q0 (or Z on q1), θ = 1.2 | **yes**: recovered 0.13 |

**Testing lesson:** for a code, test every qubit with every error type and with superposition states. Errors on "most" qubits passing proves little.

## Exercise
Put a Z error on q0 and a Z error on q1 (same block). Predict first: corrected or not?

## What I learned
- Nest the phase-flip and bit-flip codes to correct any single-qubit error.
- Bug to watch for: `ORDER = ("inner", "outer")`, so the codes are nested the wrong way round (and undone in the matching wrong order).
- Testing: for a code, test every qubit with every error type and with superposition states. Errors on "most" qubits passing proves little.

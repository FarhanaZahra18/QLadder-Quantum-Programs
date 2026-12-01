# L8-04 · Steane 7-qubit code

| | |
|---|---|
| Level | L8 Error correction · 8.2 Larger codes |
| Concept | A stabiliser (CSS) code from the classical Hamming code: the syndrome spells the faulty qubit in binary |
| Qubits | 7 |
| Prerequisites | L8-03 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Support (qubits) | Binary weight | Stabilisers |
|---|---|---|
| 3, 4, 5, 6 | 4 | X₃X₄X₅X₆ and Z₃Z₄Z₅Z₆ |
| 1, 2, 5, 6 | 2 | X₁X₂X₅X₆ and Z₁Z₂Z₅Z₆ |
| 0, 2, 4, 6 | 1 | X₀X₂X₄X₆ and Z₀Z₂Z₄Z₆ |

Qubit q belongs to the supports whose weights add up to q + 1. An X error on q flips exactly those Z-type stabilisers, so the syndrome is q + 1 in binary (Z errors: the X-type ones; Y: both).

| Error | Z-type bits | X-type bits | Fix |
|---|---|---|---|
| X on q4 | 101 | 000 | X on q4 |
| Z on q2 | 000 | 011 | Z on q2 |
| Y on q6 | 111 | 111 | X and Z on q6 |

Encoder: RY(θ) on q2, CNOT q2→q4, q2→q5 (logical X = X on q2, q4, q5), then H on the pivots q3, q1, q0 (each in only one support) and CNOTs from each pivot to the rest of its support. Stabilisers are read as expectation values (exactly ±1 for Pauli errors on code states); all 21 single Pauli errors are corrected for 4 logical states.

Compared with Shor's code: 7 qubits instead of 9 for the same protection, and X and Z errors are handled by the same small table.

## Expected output
```

        ┌───┐                                                
q_0: ───┤ H ├────────────────────■───────────────────■────■──
        ├───┤                    │                   │    │  
q_1: ───┤ H ├───────────────■────┼─────────■────■────┼────┼──
     ┌──┴───┴──┐          ┌─┴─┐┌─┴─┐       │    │    │    │  
q_2: ┤ Ry(1.2) ├──■────■──┤ X ├┤ X ├───────┼────┼────┼────┼──
     └──┬───┬──┘  │    │  └───┘└───┘       │    │    │    │  
q_3: ───┤ H ├─────┼────┼────■────■────■────┼────┼────┼────┼──
        └───┘   ┌─┴─┐  │  ┌─┴─┐  │    │    │    │  ┌─┴─┐  │  
q_4: ───────────┤ X ├──┼──┤ X ├──┼────┼────┼────┼──┤ X ├──┼──
                └───┘┌─┴─┐└───┘┌─┴─┐  │  ┌─┴─┐  │  ├───┤  │  
q_5: ────────────────┤ X ├─────┤ X ├──┼──┤ X ├──┼──┤ Y ├──┼──
                     └───┘     └───┘┌─┴─┐└───┘┌─┴─┐└───┘┌─┴─┐
q_6: ───────────────────────────────┤ X ├─────┤ X ├─────┤ X ├
                                    └───┘     └───┘     └───┘
code state: all six stabilisers = +1: True
error | qubit | syndrome (Z-type bits, X-type bits) -> fix | recovered (theta = 0, pi/2, 1.2, pi)
  x   |   0   | 001 000 -> X0 ZNone | 1.000
  x   |   1   | 010 000 -> X1 ZNone | 1.000
  x   |   2   | 011 000 -> X2 ZNone | 1.000
  x   |   3   | 100 000 -> X3 ZNone | 1.000
  x   |   4   | 101 000 -> X4 ZNone | 1.000
  x   |   5   | 110 000 -> X5 ZNone | 1.000
  x   |   6   | 111 000 -> X6 ZNone | 1.000
  y   |   0   | 001 001 -> X0 Z0 | 1.000
  y   |   1   | 010 010 -> X1 Z1 | 1.000
  y   |   2   | 011 011 -> X2 Z2 | 1.000
  y   |   3   | 100 100 -> X3 Z3 | 1.000
  y   |   4   | 101 101 -> X4 Z4 | 1.000
  y   |   5   | 110 110 -> X5 Z5 | 1.000
  y   |   6   | 111 111 -> X6 Z6 | 1.000
  z   |   0   | 000 001 -> XNone Z0 | 1.000
  z   |   1   | 000 010 -> XNone Z1 | 1.000
  z   |   2   | 000 011 -> XNone Z2 | 1.000
  z   |   3   | 000 100 -> XNone Z3 | 1.000
  z   |   4   | 000 101 -> XNone Z4 | 1.000
  z   |   5   | 000 110 -> XNone Z5 | 1.000
  z   |   6   | 000 111 -> XNone Z6 | 1.000

```

## Run it
```
python levels/L8_error_correction/L8_04_steane_7_qubit_code/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Stabiliser value | `Statevector.expectation_value(SparsePauliOp("..."))`, labels q6…q0 | `qml.expval(X(3) @ X(4) @ ...)` | `cirq.PauliString(...).expectation_from_state_vector` |
| Undo the encoder | `circuit.inverse()` | `qml.adjoint(encode)` | `cirq.inverse(ops)` |

## Buggy variant
`buggy/*_wrong_stabiliser.py`: the third stabiliser is measured on qubits 0, 2, 4, **5** instead of 0, 2, 4, 6.

| Test | Catches the bug? |
|---|---|
| no error | **no** |
| X error on q1 … q6 | **no** |
| Z error on any qubit, logical \|0⟩ | **no** |
| X error on q0 | **yes**: syndrome 000, nothing is fixed |
| Z error on q2, q4 or q6, θ = 1.2 | **yes** |
| every stabiliser is +1 on a code state | **yes**: the wrong one gives 0 |

**Testing lesson:** before decoding errors, check that each stabiliser really is +1 on an error-free code state. It is the cheapest test and catches a wrong stabiliser at once.

## Exercise
Apply X on q0 and X on q1 together. Predict first: the syndrome, the qubit that gets "fixed", and whether the logical state survives.

## What I learned
- A stabiliser (CSS) code from the classical Hamming code: the syndrome spells the faulty qubit in binary.
- Bug to watch for: the third stabiliser is measured on qubits 0, 2, 4, 5 instead of 0, 2, 4, 6.
- Testing: before decoding errors, check that each stabiliser really is +1 on an error-free code state. It is the cheapest test and catches a wrong stabiliser at once.

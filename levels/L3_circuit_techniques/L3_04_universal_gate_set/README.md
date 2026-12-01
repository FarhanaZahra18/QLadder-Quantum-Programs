# L3-04 · Universal gate set

| | |
|---|---|
| Level | L3 Circuit techniques · 3.1 Core tricks |
| Concept | {H, T, T†, CNOT} can build any circuit, exactly or approximately |
| Qubits | 1–3 |
| Prerequisites | L1-07, L2-05, L1-11 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A gate set is **universal** if every circuit can be built from it. Hardware gives only a few native gates; compilers translate everything else into them.

**Part 1: exact constructions** from H, T, T† and CNOT only, each checked against the built-in gate (equal up to global phase, L1-11):

| Gate | Built as | T-count |
|---|---|---|
| S | T T | 2 |
| Z | T⁴ | 4 |
| X | H Z H | 4 |
| Y | S X S† | 8 |
| CZ | H · CNOT · H (on target) | 0 |
| SWAP | 3 CNOTs (L2-04) | 0 |
| Toffoli | 6 CNOT + 7 T/T† + 2 H | 7 |

**T-count** (number of T and T† gates) is the usual cost measure, because T is the most expensive gate to run reliably.

**Part 2: approximation.** Most rotations, e.g. Rz(0.4), **cannot** be built exactly from H and T. But a longer {H, T} sequence gets closer:

| Max length | Error |
|---|---|
| 5 / 10 | 0.0185 (best is just T) |
| 15 | 0.0123 |
| 20 | 0.0016 |

Error = 1 − \|Tr(U†V)\|/d (0 = equal up to phase). The search is brute force over all distinct words (`common.py`); the Solovay–Kitaev algorithm finds such sequences efficiently.

## Expected output
```

                                                       ┌───┐      
q_0: ───────────────────■─────────────────────■────■───┤ T ├───■──
                        │             ┌───┐   │  ┌─┴─┐┌┴───┴┐┌─┴─┐
q_1: ───────■───────────┼─────────■───┤ T ├───┼──┤ X ├┤ Tdg ├┤ X ├
     ┌───┐┌─┴─┐┌─────┐┌─┴─┐┌───┐┌─┴─┐┌┴───┴┐┌─┴─┐├───┤└┬───┬┘└───┘
q_2: ┤ H ├┤ X ├┤ Tdg ├┤ X ├┤ T ├┤ X ├┤ Tdg ├┤ X ├┤ T ├─┤ H ├──────
     └───┘└───┘└─────┘└───┘└───┘└───┘└─────┘└───┘└───┘ └───┘      
gate    | gates used          | T-count | error vs built-in
S       | t                   |       2 | 1.1e-16
Z       | t                   |       4 | 2.2e-16
X       | h,t                 |       4 | 3.3e-16
Y       | h,t,tdg             |       8 | 4.4e-16
CZ      | cx,h                |       0 | 2.2e-16
SWAP    | cx                  |       0 | 0.0e+00
Toffoli | cx,h,t,tdg          |       7 | 4.4e-16

Approximating Rz(0.4) with {H, T} words:
  length <=  5: error 0.0185  best word T
  length <= 10: error 0.0185  best word T
  length <= 15: error 0.0123  best word HTHTHTHTHTT
  length <= 20: error 0.0016  best word HTHTTTHTHTHTHTTTHTHT

```

## Run it
```
python levels/L3_circuit_techniques/L3_04_universal_gate_set/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| T† | `qc.tdg(q)` | `qml.adjoint(qml.T)(wires=q)` | `cirq.T**-1` |
| Get the unitary | `Operator(qc).data` | `qml.matrix(fn, wire_order=...)()` | `circuit.unitary(qubit_order=...)` |
| Gate name in a list | `"tdg"` | `"Adjoint(T)"` | `ZPowGate(exponent=-0.25)` |

Qiskit's matrix is little-endian, the others are qubit-0-first, but each comparison stays inside one framework, so the order cancels out.

## Buggy variant
`buggy/*_t_instead_of_tdg.py`: in the Toffoli construction one T† (on qubit 1, near the end) is written as T.

| Test | Catches the bug? |
|---|---|
| truth table on all 8 basis inputs | no: only **phases** are wrong |
| full unitary comparison | **yes** (error 0.29) |

**Testing lesson:** a gate decomposition can pass every classical input and still be wrong. Phase errors only show up on superposition inputs, so compare unitaries (or test with \|+⟩ inputs).

## Exercise
Build Sdg (S†) from T† only. Then search `best_ht_word(common.rz(1.0), 20)`: why is T the best word for a while?

## What I learned
- {H, T, T†, CNOT} can build any circuit, exactly or approximately.
- Bug to watch for: in the Toffoli construction one T† (on qubit 1, near the end) is written as T.
- Testing: a gate decomposition can pass every classical input and still be wrong. Phase errors only show up on superposition inputs, so compare unitaries (or test with |+⟩ inputs).

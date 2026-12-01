# L10-03 · Circuit equivalence checking

| | |
|---|---|
| Level | L10 Testing & debugging · 10.1 Checking results |
| Concept | Two circuits do the same thing if their unitaries agree up to a global phase |
| Qubits | 3 |
| Prerequisites | L3-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
V = e^(ia) U ⇔ |Tr(U†V)| = d (here d = 8), and then a = arg Tr(U†V).

| Pair | Equivalent? | How |
|---|---|---|
| SWAP vs 3 CNOTs | yes | exactly equal |
| Toffoli vs 6 CNOTs + T gates | yes | exactly equal |
| CZ vs H · CNOT · H | yes | exactly equal |
| CCZ with targets permuted | yes | exactly equal |
| RZ(0.7) vs P(0.7) | yes | phase 0.35 |
| Y vs Z·X | yes | phase π/2 |
| H vs RZ · RX · RZ (all π/2) | yes | phase −π/2 |
| CRZ(0.7) vs CP(0.7) | **no** | the phase becomes relative once controlled |
| CNOT 0→1 vs 1→0 | no | |
| T vs S | no | |
| SWAP with a typo (last CNOT reversed) | no | |

The verdicts agree with each framework's own check.

## Expected output
```

B side of toffoli_decomposition:
                                                       ┌───┐      
q_0: ───────────────────■─────────────────────■────■───┤ T ├───■──
                        │             ┌───┐   │  ┌─┴─┐┌┴───┴┐┌─┴─┐
q_1: ───────■───────────┼─────────■───┤ T ├───┼──┤ X ├┤ Tdg ├┤ X ├
     ┌───┐┌─┴─┐┌─────┐┌─┴─┐┌───┐┌─┴─┐┌┴───┴┐┌─┴─┐├───┤└┬───┬┘└───┘
q_2: ┤ H ├┤ X ├┤ Tdg ├┤ X ├┤ T ├┤ X ├┤ Tdg ├┤ X ├┤ T ├─┤ H ├──────
     └───┘└───┘└─────┘└───┘└───┘└───┘└─────┘└───┘└───┘ └───┘      
pair                     expected  ours Operator.equiv exact entries   phase
swap_from_3cx                True  True           True          True   0.000
toffoli_decomposition        True  True           True          True   0.000
cz_from_cx                   True  True           True          True   0.000
ccz_symmetric                True  True           True          True   0.000
rz_vs_p                      True  True           True         False   0.350
y_vs_zx                      True  True           True         False   1.571
hadamard_from_rotations      True  True           True         False  -1.571
crz_vs_cp                   False False          False         False     nan
cx_reversed                 False False          False         False     nan
t_vs_s                      False False          False         False     nan
swap_typo                   False False          False         False     nan

```

## Run it
```
python levels/L10_testing_debugging/L10_03_circuit_equivalence/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Unitary | `Operator(qc.reverse_bits()).data` | `qml.matrix(fn, wire_order=[0, 1, 2])` | `cirq.unitary(circuit)` |
| Library check (ignores global phase) | `Operator.equiv` | none; phase removed, then `qml.math.allclose` | `cirq.allclose_up_to_global_phase` |
| Phase gate | `p` | `qml.PhaseShift` | `cirq.ZPowGate(exponent=t/π)` |

Cirq builds the unitary only on the qubits a circuit uses, so every circuit gets identity gates on all 3 qubits first.

## Buggy variant
`buggy/*_global_phase_not_ignored.py`: the checker compares the unitaries entry by entry.

| Test | Catches the bug? |
|---|---|
| exactly equal pairs (SWAP, Toffoli, CZ, CCZ) | **no** |
| different pairs, including CRZ vs CP | **no**: still rejected |
| RZ vs P, Y vs Z·X, H vs rotations | **yes**: wrongly called different |
| disagreement with the library check | **yes** |

**Testing lesson:** include pairs that are equal only up to a global phase. Otherwise a checker that is too strict looks correct.

## Exercise
Which single-qubit gate, added to CP(0.7), makes it equivalent to CRZ(0.7)? Predict the gate and the qubit, then add the pair and check.

## What I learned
- Two circuits do the same thing if their unitaries agree up to a global phase.
- Bug to watch for: the checker compares the unitaries entry by entry.
- Testing: include pairs that are equal only up to a global phase. Otherwise a checker that is too strict looks correct.

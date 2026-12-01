# L6-03 · Pauli grouping for measurement

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.1 Building blocks |
| Concept | Fewer circuits per Hamiltonian: measure qubit-wise commuting terms together |
| Qubits | 4 |
| Prerequisites | L6-01, L6-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
H has **10 Pauli terms** on 4 qubits. Measuring each term on its own (L6-01) needs 10 circuits.

**Qubit-wise commuting (QWC):** on every qubit, the two letters are equal or one of them is I. QWC terms share one measurement basis, so **one circuit** measures the whole group.

| Group | Basis | Terms |
|---|---|---|
| 1 | ZZZZ | ZZII, IZZI, IIZZ, ZIIZ |
| 2 | XXXX | XXII, IXXI, XIIX, IIXX, XIII |
| 3 | YYZZ | YYII |

So **3 circuits instead of 10**, with the same ⟨H⟩. Qiskit's `group_commuting(qubit_wise=True)` and PennyLane's `group_observables(…, "qwc")` also find 3 groups.

| Pair | Commute? | Qubit-wise? |
|---|---|---|
| ZZII, IZZI | yes | yes |
| XXII, YYII | **yes** (2 anticommuting positions) | **no** |
| XIII, ZIII | no | no |

## Expected output
```

     ┌─────────┐      ┌─────────┐                       
q_0: ┤ Ry(0.3) ├───■──┤ Rx(0.5) ├───────────────────────
     ├─────────┤ ┌─┴─┐└─────────┘┌──────────┐           
q_1: ┤ Ry(1.1) ├─┤ X ├─────■─────┤ Rx(-0.4) ├───────────
     ├─────────┴┐└───┘   ┌─┴─┐   └──────────┘┌─────────┐
q_2: ┤ Ry(-0.7) ├────────┤ X ├────────■──────┤ Rx(0.9) ├
     └┬───────┬─┘        └───┘      ┌─┴─┐    ├─────────┤
q_3: ─┤ Ry(2) ├─────────────────────┤ X ├────┤ Rx(0.2) ├
      └───────┘                     └───┘    └─────────┘
10 terms -> 3 qubit-wise commuting groups (Qiskit group_commuting(qubit_wise=True): 3)
  basis ZZZZ: +0.5*ZZII, +0.5*IZZI, +0.5*IIZZ, +0.2*ZIIZ
  basis XXXX: +0.3*XXII, -0.4*IXXI, -0.25*XIIX, +0.35*IIXX, +0.6*XIII
  basis YYZZ: +0.3*YYII
state          | grouped <H> | exact <H> | classical | circuits
real ansatz    | -0.1104     | -0.1104   | -0.1104   | 3 (not 10)
complex ansatz | -0.1968     | -0.1968   | -0.1968   | 3 (not 10)
GHZ            | +1.7000     | +1.7000   | +1.7000   | 3 (not 10)
|0000>         | +1.7000     | +1.7000   | +1.7000   | 3 (not 10)

```

## Run it
```
python levels/L6_variational_hybrid/L6_03_pauli_grouping/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Built-in grouping | `SparsePauliOp.group_commuting(qubit_wise=True)` | `qml.pauli.group_observables(obs, grouping_type="qwc")` | none in core |
| Used here | hand-written greedy (same in all three) + Qiskit as check | hand-written + PennyLane as check | hand-written |

## Buggy variant
`buggy/*_groups_non_qwc_terms.py`: terms are grouped when they commute as operators, not qubit-wise. YYII joins the XX group and is measured in the X basis, so it reports ⟨XXII⟩.

| Test | Catches the bug? |
|---|---|
| number of circuits = 3 | **no**: still 3 (different groups) |
| a Hamiltonian with no XX/YY-type pairs | **no** |
| GHZ state and \|0000⟩ | **no**: ⟨XXII⟩ = ⟨YYII⟩ = 0 there |
| ansatz states | **yes**: off by 0.05 to 0.08 |
| "every group is QWC" check | **yes** |

**Testing lesson:** a grouping bug only shows when the mixed-up terms have different values. Check the grouping rule itself, not just the final number on simple states.

## Exercise
Add the term 0.1·ZZZZ. Which group does it join? Then add 0.1·YYYY: how many circuits now?

## What I learned
- Fewer circuits per Hamiltonian: measure qubit-wise commuting terms together.
- Bug to watch for: terms are grouped when they commute as operators, not qubit-wise.
- Testing: a grouping bug only shows when the mixed-up terms have different values. Check the grouping rule itself, not just the final number on simple states.

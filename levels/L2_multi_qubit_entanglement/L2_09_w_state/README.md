# L2-09 · W state

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.2 Entangled states |
| Concept | A different kind of 3-qubit entanglement |
| Qubits | 3 |
| Prerequisites | L2-08, L1-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
**W = (\|100⟩ + \|010⟩ + \|001⟩)/√3**: exactly one qubit is 1, each with probability 1/3, and you can't know which until you measure.

**Recipe** (qubit 0 first):
1. RY(θ) on q0, with cos(θ/2) = √(2/3), so q0 = 1 with probability 1/3.
2. If q0 = 0, split q1 50/50 (a controlled-RY(π/2) that fires on q0 = 0, made by wrapping the control in X gates).
3. Set q2 = 1 XOR q0 XOR q1 (X, then two CNOTs). This gives 1 only when q0 = q1 = 0.

## GHZ vs W
| | GHZ (L2-08) | W |
|---|---|---|
| State | (\|000⟩ + \|111⟩)/√2 | (\|100⟩ + \|010⟩ + \|001⟩)/√3 |
| Measure qubit 2, get 0 | qubits 0, 1 left in \|00⟩: **no entanglement** | left in (\|10⟩ + \|01⟩)/√2: **still a Bell pair** |
| Concurrence of the rest | 0 | 1 |

They're genuinely different: no local operations can turn one into the other. GHZ is "all or nothing"; W is robust to losing a qubit.

## Expected output
```
     ┌───────────┐┌───┐           ┌───┐          
q_0: ┤ Ry(1.231) ├┤ X ├─────■─────┤ X ├──■───────
     └───────────┘└───┘┌────┴────┐└───┘  │       
q_1: ──────────────────┤ Ry(π/2) ├───────┼────■──
         ┌───┐         └─────────┘     ┌─┴─┐┌─┴─┐
q_2: ────┤ X ├─────────────────────────┤ X ├┤ X ├
         └───┘                         └───┘└───┘
Statevector: [0.   +0.j 0.577+0.j 0.577+0.j 0.   +0.j 0.577+0.j 0.   +0.j 0.   +0.j
 0.   +0.j]
Counts: {'001': 991, '010': 1000, '100': 1009}   <- 100, 010, 001, each ~1/3
Lose qubit 2 (reads 0): concurrence of the rest = 1.0   (GHZ would give 0)
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_09_w_state/qiskit_impl.py
```

## Framework differences
| Controlled-RY | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| | `qc.cry(angle, control, target)` | `qml.CRY(angle, wires=[control, target])` | `cirq.ry(angle).controlled().on(control, target)` |

None of them has a one-line "control on 0", so we wrap the control in X gates (Qiskit also offers `ctrl_state=0` on controlled gates).
`common.py` holds the NumPy helper for the "lose a qubit" check.

## Buggy variant
`buggy/*_wrong_angle.py`: uses cos(θ/2) = √(1/3) instead of √(2/3), an easy mix-up. You still see only 100, 010 and 001, so it *looks* like a W state, but "100" appears ~2/3 of the time instead of 1/3. Only checking the **weights** catches it.

## Exercise
Measure qubit 2 of the W state and get **1**. What state are qubits 0 and 1 in now? Is it entangled?

## What I learned
- A different kind of 3-qubit entanglement.
- Bug to watch for: uses cos(θ/2) = √(1/3) instead of √(2/3), an easy mix-up. You still see only 100, 010 and 001, so it *looks* like a W state, but "100" appears ~2/3 of the time instead of 1/3.

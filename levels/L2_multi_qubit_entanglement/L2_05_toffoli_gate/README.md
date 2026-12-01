# L2-05 · Toffoli gate (CCX)

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.1 Multi-qubit gates |
| Concept | Doubly-controlled NOT = reversible AND |
| Qubits | 3 |
| Prerequisites | L2-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Toffoli flips the **target** (qubit 2) only when **both** controls (qubits 0 and 1) are 1:
**q2 → q2 XOR (q0 AND q1)**

| q0 q1 q2 | → | | q0 q1 q2 | → |
|---|---|---|---|---|
| 000 | 000 | | 100 | 100 |
| 001 | 001 | | 101 | 101 |
| 010 | 010 | | **110** | **111** |
| 011 | 011 | | **111** | **110** |

**Reversible AND:** start the target at 0 and it ends up holding q0 AND q1, while q0 and q1 are kept. Nothing is erased, so the gate can be undone (apply it again).
Toffoli + H is enough to build any quantum circuit, and Toffoli alone can run any classical logic circuit.

**Cost on hardware:** no chip has a native Toffoli. Compiled to CNOT + single-qubit gates, **one Toffoli needs 6 CNOTs**. The Qiskit version computes this with `transpile`.

## Expected output
```
     ┌───┐ ░      
q_0: ┤ X ├─░───■──
     ├───┤ ░   │  
q_1: ┤ X ├─░───■──
     └───┘ ░ ┌─┴─┐
q_2: ──────░─┤ X ├
           ░ └───┘
Truth table (q0 q1 q2 -> out): {'000': '000', '001': '001', '010': '010', '011': '011', '100': '100', '101': '101', '110': '111', '111': '110'}
AND: {'0 AND 0': 0, '0 AND 1': 0, '1 AND 0': 0, '1 AND 1': 1}
CNOTs needed for one Toffoli on hardware: 6
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_05_toffoli_gate/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Toffoli | `qc.ccx(c1, c2, t)` | `qml.Toffoli(wires=[c1, c2, t])` | `cirq.TOFFOLI(c1, c2, t)` or `cirq.CCX` |

All three: controls first, target last.

## Buggy variant
`buggy/*_missing_control.py`: one control is missing, so it's a CNOT from qubit 0. The case "1 AND 1 = 1" still comes out right, which is the one people usually check. But "1 AND 0" gives 1. The full 8-row truth table catches it.

## Exercise
Build OR from Toffoli and X gates. (Hint: a OR b = NOT(NOT a AND NOT b).)

## What I learned
- Doubly-controlled NOT = reversible AND.
- Bug to watch for: one control is missing, so it's a CNOT from qubit 0. The case "1 AND 1 = 1" still comes out right, which is the one people usually check.

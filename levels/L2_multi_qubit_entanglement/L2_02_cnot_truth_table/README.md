# L2-02 · CNOT truth table

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.1 Multi-qubit gates |
| Concept | Controlled flip: target → target XOR control |
| Qubits | 2 |
| Prerequisites | L2-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
CNOT flips the **target** qubit only when the **control** qubit is 1. In classical terms: target ← target XOR control.

Truth table, bitstrings written **qubit 0 first** (L2-01):

| Input q0 q1 | CNOT(control 0 → target 1) | CNOT(control 1 → target 0) |
|---|---|---|
| 00 | 00 | 00 |
| 01 | 01 | **11** |
| 10 | **11** | 10 |
| 11 | **10** | **01** |

**Direction matters:** swapping control and target gives a different gate.

## Expected output
```
     ┌───┐ ░      
q_0: ┤ X ├─░───■──
     └───┘ ░ ┌─┴─┐
q_1: ──────░─┤ X ├
           ░ └───┘
Input q0q1 -> output, CNOT(control=0, target=1): {'00': '00', '01': '01', '10': '11', '11': '10'}
Input q0q1 -> output, CNOT(control=1, target=0): {'00': '00', '01': '11', '10': '10', '11': '01'}
Sampled, input 10: {'11': 100}
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_02_cnot_truth_table/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| CNOT | `qc.cx(control, target)` | `qml.CNOT(wires=[control, target])` | `cirq.CNOT(control, target)` |
| Drawn as | ● on control, ⊕ on target | (same) | @ on control, X on target |

All three put the **control first**. Only Qiskit needs bitstrings reversed (little-endian).

## Buggy variant
`buggy/*_swapped_control_target.py`: control and target swapped. Input 00 gives the right answer either way, so a test that only tries 00 misses it. Testing the full truth table catches it.

## Exercise
Apply CNOT twice in a row. What gate do you get? Check with `truth_table`.

## What I learned
- Controlled flip: target → target XOR control.
- Bug to watch for: control and target swapped. Input 00 gives the right answer either way, so a test that only tries 00 misses it.

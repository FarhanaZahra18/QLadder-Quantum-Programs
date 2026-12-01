# L3-06 · Custom unitary gates

| | |
|---|---|
| Level | L3 Circuit techniques · 3.1 Core tricks |
| Concept | Turn any unitary matrix into a gate |
| Qubits | 1–3 |
| Prerequisites | L2-01, L1-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
If you know a gate's matrix, you can use it directly, even if the framework has no built-in gate for it. The compiler decomposes it later (L3-04).

| Matrix | What it is |
|---|---|
| √X (V) | "half a NOT": V·V = X |
| controlled-V | V on q1 only when q0 = 1; CV·CV = CNOT |
| iSWAP | swaps \|01⟩ and \|10⟩ with a phase i |
| random 1–3 qubit | checks the general case |

Every program checks that the circuit's matrix equals the input matrix.

**Rule:** a gate must be **unitary** (U†U = I). Non-unitary matrices are rejected.

**Bit-order trap:** matrices here are written **qubit-0-first** (textbook order \|00⟩, \|01⟩, \|10⟩, \|11⟩ with q0 on the left). Qiskit reads matrices little-endian, so the qubit list must be reversed (L2-01).

## Expected output
```

     ┌───┐ ░ ┌─────┐
q_0: ┤ X ├─░─┤1    ├
     └───┘ ░ │  CV │
q_1: ──────░─┤0    ├
           ░ └─────┘
V @ V == X: True
CV     circuit matrix == U: True
iSWAP  circuit matrix == U: True
random circuit matrix == U: True
CV on |00>: probabilities [1. 0. 0. 0.]
CV on |01>: probabilities [0. 1. 0. 0.]
CV on |10>: probabilities [0.  0.  0.5 0.5]
CV on |11>: probabilities [0.  0.  0.5 0.5]
non-unitary matrix rejected: matrix is not unitary

```

## Run it
```
python levels/L3_circuit_techniques/L3_06_custom_unitary/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Add a matrix gate | `qc.unitary(U, [1, 0])` **(reversed)** | `qml.QubitUnitary(U, wires=[0, 1])` | `cirq.MatrixGate(U).on(q0, q1)` |
| Non-unitary matrix | raises `ValueError` | **accepted silently** (`unitary_check=True` only warns) | raises `ValueError` |

In the Qiskit drawing, the `CV` box shows `1` next to q_0 and `0` next to q_1: that is the reversal at work (q1 is the least-significant bit of the matrix).

Because PennyLane accepts non-unitary matrices, all three implementations check unitarity themselves (`common.require_unitary`).

## Buggy variant
`buggy/*_wrong_matrix_ordering.py`: the matrix is put on the qubits in the wrong order (Qiskit: list not reversed; PennyLane/Cirq: list reversed when it shouldn't be). q0 and q1 swap roles, so controlled-V becomes "control q1, target q0".

| Test | Catches the bug? |
|---|---|
| any 1-qubit matrix | no |
| iSWAP (symmetric in q0, q1) | no |
| controlled-V on input \|00⟩ | no |
| controlled-V matrix, or input \|01⟩ | **yes** |

**Testing lesson:** gates that look the same with qubits swapped (SWAP, iSWAP, CZ) can't catch an ordering bug. Test with an asymmetric gate.

## Exercise
Is CZ symmetric in its two qubits? Check with `common.swap_qubit_order`, then predict whether it would catch the bug.

## What I learned
- Turn any unitary matrix into a gate.
- Bug to watch for: the matrix is put on the qubits in the wrong order (Qiskit: list not reversed; PennyLane/Cirq: list reversed when it shouldn't be). q0 and q1 swap roles, so controlled-V becomes "control q1, target q0".
- Testing: gates that look the same with qubits swapped (SWAP, iSWAP, CZ) can't catch an ordering bug. Test with an asymmetric gate.

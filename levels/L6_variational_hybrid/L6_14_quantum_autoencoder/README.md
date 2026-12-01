# L6-14 · Quantum autoencoder

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.3 Quantum ML |
| Concept | Compress quantum states into fewer qubits and decode them again |
| Qubits | 3 (2 input + 1 fresh qubit for decoding) |
| Prerequisites | L3-05, L6-09 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Input family on (q0, q1): \|ψ(a)⟩ = cos a·\|00⟩ + sin a·\|11⟩. These states only use 2 of the 4 basis states, so **1 qubit** is enough to hold them.

| Step | Here |
|---|---|
| Encode | U(t) on (q0, q1): RY·RY, CNOT, RY·RY |
| Train | maximise P(trash q1 = 0), averaged over 5 training states; parameter-shift gradient descent, lr 0.4, 60 steps |
| Throw away the trash | q1 is discarded; a **fresh** q2 = \|0⟩ takes its place |
| Decode | U(t)† on (q0, q2) |
| Check | fidelity of the reconstructed (q0, q2) state with \|ψ(a)⟩, on train and 4 unseen test states |

A perfect encoder exists: with all angles 0, U is just a CNOT, which maps \|ψ(a)⟩ to (cos a·\|0⟩ + sin a·\|1⟩)⊗\|0⟩.

## Expected output
```

     ┌─────────┐     ┌─────────┐      ┌─────────┐ ░ ┌──────────┐     ┌──────────┐
q_0: ┤ Ry(0.4) ├──■──┤ Ry(0.5) ├───■──┤ Ry(0.8) ├─░─┤ Ry(-0.8) ├──■──┤ Ry(-0.5) ├
     └─────────┘┌─┴─┐├─────────┴┐┌─┴─┐├─────────┤ ░ └──────────┘  │  └──────────┘
q_1: ───────────┤ X ├┤ Ry(-0.4) ├┤ X ├┤ Ry(0.3) ├─░───────────────┼──────────────
                └───┘└──────────┘└───┘└─────────┘ ░ ┌──────────┐┌─┴─┐┌─────────┐ 
q_2: ─────────────────────────────────────────────░─┤ Ry(-0.3) ├┤ X ├┤ Ry(0.4) ├─
                                                  ░ └──────────┘└───┘└─────────┘ 
training cost 1 - P(trash = 0) at steps 0 / 10 / 30 / 60: 0.14107 / 0.00078 / 0.00000 / 0.00000
a     | P(trash=0) | reconstruction fidelity | untrained encoder
0.20 train | 1.00000    | 1.00000                 | 0.82181
0.70 train | 1.00000    | 1.00000                 | 0.65654
1.10 train | 1.00000    | 1.00000                 | 0.65130
1.60 train | 1.00000    | 1.00000                 | 0.78942
2.30 train | 1.00000    | 1.00000                 | 0.96567
0.45 test  | 1.00000    | 1.00000                 | 0.72624
1.35 test  | 1.00000    | 1.00000                 | 0.70964
2.00 test  | 1.00000    | 1.00000                 | 0.90762
2.90 test  | 1.00000    | 1.00000                 | 0.95849

```

## Run it
```
python levels/L6_variational_hybrid/L6_14_quantum_autoencoder/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Decoder on other qubits | `qc.compose(U.inverse(), qubits=[0, 2])` | `qml.adjoint(encoder)(t, wires=(0, 2))` | `cirq.inverse(encoder(t, (0, 2)))` |
| Reduced state on (q0, q2) | statevector + partial trace (`common.reduced_fidelity`), same in all three | | |

## Buggy variant
`buggy/*_trash_not_reset.py`: the decoder acts on the **old** trash qubit q1 instead of a fresh \|0⟩. Then U† exactly undoes U, so the reconstruction is perfect for **any** encoder.

| Test | Catches the bug? |
|---|---|
| training cost goes to 0 | **no**: training never sees the decoder |
| reconstruction fidelity = 1 after training | **no** |
| untrained encoder still reconstructs perfectly | **yes**: should be 0.65 to 0.97 |

**Testing lesson:** a result that is perfect even without training is a warning sign. Always run a control (untrained or random parameters) that should fail.

## Exercise
Add the input \|01⟩ (outside the family) to the test states. Predict first: what reconstruction fidelity will the trained autoencoder give, and why?

## What I learned
- Compress quantum states into fewer qubits and decode them again.
- Bug to watch for: the decoder acts on the old trash qubit q1 instead of a fresh |0⟩.
- Testing: a result that is perfect even without training is a warning sign. Always run a control (untrained or random parameters) that should fail.

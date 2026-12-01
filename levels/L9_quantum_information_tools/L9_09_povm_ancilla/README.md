# L9-09 · POVM using an ancilla

| | |
|---|---|
| Level | L9 Quantum information tools · 9.3 Channels & measurement |
| Concept | A generalised measurement with more than two outcomes on one qubit, built from one extra qubit |
| Qubits | 2 (1 + ancilla) |
| Prerequisites | L1-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
A POVM is a set of positive operators Eₖ with Σ Eₖ = I; outcome k has probability Tr(Eₖ ρ).

**Naimark dilation:** write Eₖ = |vₖ⟩⟨vₖ|, stack the rows ⟨vₖ| into a 4 × 2 isometry V, complete it to a 4 × 4 unitary, apply it to |ψ⟩|0⟩ and measure both qubits (outcome k = 2·q0 + q1).

| POVM | Elements | Example |
|---|---|---|
| unambiguous discrimination of \|0⟩, \|+⟩ | "it was \|+⟩", "it was \|0⟩", "don't know" | never wrong; success 1 − 1/√2 = 0.293 |
| trine | ⅔ \|tₖ⟩⟨tₖ\|, 120° apart in the X–Z plane | \|0⟩ → (0.667, 0.167, 0.167) |
| SIC (tetrahedron) | ½ \|tₖ⟩⟨tₖ\| | \|0⟩ → (0.5, 0.167, 0.167, 0.167) |

From the 4 SIC probabilities the Bloch vector comes back: r = 3 Σ pₖ tₖ.

## Expected output
```

        ┌─────────┐┌─────────┐┌────────┐ ░ ┌─┐   
   q_0: ┤ Ry(1.1) ├┤ Rz(0.4) ├┤1       ├─░─┤M├───
        └─────────┘└─────────┘│  U_sic │ ░ └╥┘┌─┐
   q_1: ──────────────────────┤0       ├─░──╫─┤M├
                              └────────┘ ░  ║ └╥┘
meas: 2/════════════════════════════════════╩══╩═
                                            0  1 
usd: 3 elements, sum = I: True
    |0      > circuit [0.     0.2929 0.7071 0.    ]   Tr(E rho) [0.     0.2929 0.7071]
    |1      > circuit [0.5858 0.2929 0.1213 0.    ]   Tr(E rho) [0.5858 0.2929 0.1213]
    |+      > circuit [0.2929 0.     0.7071 0.    ]   Tr(E rho) [0.2929 0.     0.7071]
    |+i     > circuit [0.2929 0.2929 0.4142 0.    ]   Tr(E rho) [0.2929 0.2929 0.4142]
    |generic> circuit [0.16   0.0525 0.7875 0.    ]   Tr(E rho) [0.16   0.0525 0.7875]
trine: 3 elements, sum = I: True
    |0      > circuit [0.6667 0.1667 0.1667 0.    ]   Tr(E rho) [0.6667 0.1667 0.1667]
    |1      > circuit [0.  0.5 0.5 0. ]   Tr(E rho) [0.  0.5 0.5]
    |+      > circuit [0.3333 0.622  0.0447 0.    ]   Tr(E rho) [0.3333 0.622  0.0447]
    |+i     > circuit [0.3333 0.3333 0.3333 0.    ]   Tr(E rho) [0.3333 0.3333 0.3333]
    |generic> circuit [0.4845 0.4947 0.0208 0.    ]   Tr(E rho) [0.4845 0.4947 0.0208]
sic: 4 elements, sum = I: True
    |0      > circuit [0.5    0.1667 0.1667 0.1667]   Tr(E rho) [0.5    0.1667 0.1667 0.1667]
    |1      > circuit [0.     0.3333 0.3333 0.3333]   Tr(E rho) [0.     0.3333 0.3333 0.3333]
    |+      > circuit [0.25   0.4857 0.1321 0.1321]   Tr(E rho) [0.25   0.4857 0.1321 0.1321]
    |+i     > circuit [0.25   0.25   0.4541 0.0459]   Tr(E rho) [0.25   0.25   0.4541 0.0459]
    |generic> circuit [0.3634 0.4057 0.1863 0.0446]   Tr(E rho) [0.3634 0.4057 0.1863 0.0446]
USD: input |0> says '+' with p = 0.0000; input |+> says '0' with p = 0.0000; success 0.2929 = 1 - 1/sqrt 2 = 0.2929

```

## Run it
```
python levels/L9_quantum_information_tools/L9_09_povm_ancilla/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Apply the 4 × 4 unitary | `qc.unitary(U, [1, 0])`: first listed qubit is the low bit | `qml.QubitUnitary(U, wires=[0, 1])` | `cirq.MatrixGate(U).on(q0, q1)` |
| Probabilities | `Statevector(qc.reverse_bits()).probabilities()` | `qml.probs(wires=[0, 1])` | \|ψ\|² from `Simulator` |

## Buggy variant
`buggy/*_elements_dont_sum_to_identity.py`: the SIC elements get weight ¼ instead of ½, so they sum to I/2.

| Test | Catches the bug? |
|---|---|
| USD and trine POVMs | **no** |
| circuit outcome probabilities | **no**: completing V to a unitary normalises it again |
| every element is positive | **no** |
| Σ Eₖ = I | **yes** |
| Σ Tr(Eₖ ρ) = 1 | **yes**: 0.5 |
| circuit equals Tr(Eₖ ρ) | **yes** |

**Testing lesson:** a downstream step can hide an upstream bug. Here the circuit still gives the right probabilities, while the POVM elements themselves are wrong. Test both, and check that they agree.

## Exercise
Unambiguously discriminate |0⟩ and |+i⟩ instead. Is the success probability the same? Predict, then build the elements.

## What I learned
- A generalised measurement with more than two outcomes on one qubit, built from one extra qubit.
- Bug to watch for: the SIC elements get weight ¼ instead of ½, so they sum to I/2.
- Testing: a downstream step can hide an upstream bug. Here the circuit still gives the right probabilities, while the POVM elements themselves are wrong. Test both, and check that they agree.

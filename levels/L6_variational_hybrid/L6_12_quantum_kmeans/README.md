# L6-12 · Quantum k-means (swap-test distance)

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.3 Quantum ML |
| Concept | Clustering with distances measured by a swap test |
| Qubits | 3 (1 ancilla + 2 one-qubit states) |
| Prerequisites | L3-05 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Each data point is an angle t, stored as \|t⟩ = RY(t)\|0⟩. Distance d = 1 − \|⟨a\|b⟩\|² (infidelity).

| Swap test | |
|---|---|
| Circuit | ancilla q0: H, CSWAP(q0, q1, q2), H; point on q1, centroid on q2 |
| Result | P(q0 = 0) = (1 + \|⟨a\|b⟩\|²)/2 |
| So | \|⟨a\|b⟩\|² = **2·P0 − 1** |

| k-means | Here |
|---|---|
| Data | 12 angles, 3 clusters around 0.4, 1.6 and 2.8 (seeded noise) |
| Start | centroids 0.0, 1.0, 2.0 |
| Assign | each point to the nearest centroid by swap-test distance (quantum) |
| Update | centroid = mean angle of its points (classical) |
| Stop | when no label changes |

## Expected output
```

          ┌───┐        ┌───┐
q_0: ─────┤ H ├──────■─┤ H ├
     ┌────┴───┴────┐ │ └───┘
q_1: ┤ Ry(0.30223) ├─X──────
     └──┬───────┬──┘ │      
q_2: ───┤ Ry(0) ├────X──────
        └───────┘           
swap test for angles 0.4 and 2.0: P(q0=0) = 0.7427 -> |<a|b>|^2 = 0.4854 (classical 0.4854)
data angles : [0.302, 0.374, 0.65, 0.499, 1.48, 1.401, 1.563, 1.663, 2.958, 3.066, 2.417, 2.779]
labels      : [0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 2, 2] (converged after 3 assignment rounds)
centroids   : [0.4561, 1.5267, 2.8052]  true centres [0.4, 1.6, 2.8]
distance of each point to its centroid: [0.0059, 0.0017, 0.0093, 0.0005, 0.0006, 0.0039, 0.0003, 0.0046, 0.0058, 0.017, 0.0372, 0.0002]

```

## Run it
```
python levels/L6_variational_hybrid/L6_12_quantum_kmeans/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Controlled-SWAP | `qc.cswap(0, 1, 2)` | `qml.CSWAP(wires=[0, 1, 2])` | `cirq.CSWAP(q0, q1, q2)` |
| P(q0 = 0) | `probabilities([0])[0]` | `qml.probs(wires=0)[0]` | sum of the first half of the state vector |

## Buggy variant
`buggy/*_swap_test_misread.py`: P0 is used directly as \|⟨a\|b⟩\|² (instead of 2·P0 − 1), so every distance is **half** its true value.

| Test | Catches the bug? |
|---|---|
| final cluster labels | **no**: identical |
| final centroids | **no**: identical |
| distance of a state to itself = 0 | **no** |
| distance between orthogonal states = 1 | **yes**: gives 0.5 |
| distance values vs classical | **yes**: all halved |

**Testing lesson:** k-means only uses which distance is smallest, so any monotonic error (halving, squaring) is invisible in the clustering. Test the measured quantity itself on known cases.

## Exercise
Change the start centroids to 0.0, 0.1, 0.2. Predict first: does k-means still find the 3 clusters? How many rounds does it need?

## What I learned
- Clustering with distances measured by a swap test.
- Bug to watch for: P0 is used directly as |⟨a|b⟩|² (instead of 2·P0 − 1), so every distance is half its true value.
- Testing: k-means only uses which distance is smallest, so any monotonic error (halving, squaring) is invisible in the clustering. Test the measured quantity itself on known cases.

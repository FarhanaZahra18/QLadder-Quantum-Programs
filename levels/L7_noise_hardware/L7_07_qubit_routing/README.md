# L7-07 · Qubit mapping and routing

| | |
|---|---|
| Level | L7 Noise & hardware · 7.2 Compilation |
| Concept | Insert SWAPs so every two-qubit gate acts on connected qubits, and track where each qubit ends up |
| Qubits | 4 |
| Prerequisites | L7-06 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Program: H q0, CNOT 0 → 3, RY(0.4) q1, CNOT 1 → 3, CNOT 2 → 0, RY(0.9) q3. Device: a line 0 – 1 – 2 – 3.

The router is plain Python in `common.py`, so all three frameworks route the same way:

| Step | Rule |
|---|---|
| Layout | logical qubit l starts on physical qubit l |
| CNOT on non-neighbours | SWAP the control one step along the shortest path until it is next to the target |
| After a SWAP | update the layout: the two logical qubits trade places |
| Check | every CNOT **and every SWAP** on neighbours · U_routed = P_layout · U_program |

| Gate | SWAPs | Layout after (logical → physical) |
|---|---|---|
| CNOT 0 → 3 | (0, 1), (1, 2) | [2, 0, 1, 3] |
| CNOT 1 → 3 | (0, 1), (1, 2) | [1, 2, 0, 3] |
| CNOT 2 → 0 | none: now neighbours | [1, 2, 0, 3] |

The SWAPs are not undone, so the result comes out on different qubits. Reading q0 at the end means reading physical qubit 1.

## Expected output
```

        ┌───┐                ┌───┐   
q_0: ───┤ H ├─────■──────────┤ X ├───
     ┌──┴───┴──┐  │          └─┬─┘   
q_1: ┤ Ry(0.4) ├──┼────■───────┼─────
     └─────────┘  │    │       │     
q_2: ─────────────┼────┼───────■─────
                ┌─┴─┐┌─┴─┐┌─────────┐
q_3: ───────────┤ X ├┤ X ├┤ Ry(0.9) ├
                └───┘└───┘└─────────┘
     ┌───┐   ┌─────────┐                        
q_0: ┤ H ├─X─┤ Ry(0.4) ├──X───────■─────────────
     └───┘ │ └─────────┘  │     ┌─┴─┐           
q_1: ──────X──────X───────X───X─┤ X ├───────────
                  │           │ └───┘           
q_2: ─────────────X───────■───X───■─────────────
                        ┌─┴─┐   ┌─┴─┐┌─────────┐
q_3: ───────────────────┤ X ├───┤ X ├┤ Ry(0.9) ├
                        └───┘   └───┘└─────────┘
SWAPs inserted: 4 | final layout (logical -> physical): [1, 2, 0, 3]
all two-qubit gates (CNOTs and SWAPs) on neighbours: True
routed = layout permutation x program: True

```

## Run it
```
python levels/L7_noise_hardware/L7_07_qubit_routing/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 2 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L7_07_hardware.py`.

|  | Distance from ideal | CZ gates after IBM's compiler |
|---|---|---|
| original program | 0.027 | 3 |
| our routed circuit, relabelled | 0.036 | 15 |
| our routed circuit, NOT relabelled | 0.492 | 15 |

Forgetting the final layout gives a wrong answer on real hardware too. IBM's compiler placed the original program on qubits that needed no SWAPs at all (3 CZ), while our line router added 12 extra CZ: choosing a good layout can matter more than routing.

```
python levels/L7_noise_hardware/L7_07_qubit_routing/hardware.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| SWAP gate | `qc.swap(a, b)` | `qml.SWAP(wires=[a, b])` | `cirq.SWAP(qa, qb)` |
| Unitary, q0 first | `Operator(qc).reverse_qargs()` | `qml.matrix(f, wire_order=[0, 1, 2, 3])` | `circuit.unitary(qubit_order=Q)` |
| Built-in router (L7-06) | `transpile(coupling_map=…)`, SABRE | `qml.transforms.transpile`: limited | `cirq.RouteCQC` |

## Buggy variant
`buggy/*_swap_on_non_neighbours.py`: the control is moved with one SWAP straight to the qubit next to the target, e.g. SWAP(0, 2) on the line.

| Test | Catches the bug? |
|---|---|
| routed = layout permutation × program | **no**: a simulator lets any two qubits interact |
| every CNOT on neighbours | **no**: after the jump, the CNOT is on neighbours |
| every two-qubit gate on neighbours, SWAPs included | **yes**: SWAP(0, 2) |
| SWAP count by hand (4) | **yes**: only 2 |

**Testing lesson:** check the gates the tool added, not only the gates you wrote. A SWAP is a two-qubit gate too.

## Exercise
Change the device to a ring by adding (3, 0) to `COUPLING`. Predict first: how many SWAPs are needed, and what is the final layout?

## What I learned
- Insert SWAPs so every two-qubit gate acts on connected qubits, and track where each qubit ends up.
- Bug to watch for: the control is moved with one SWAP straight to the qubit next to the target, e.g. SWAP(0, 2), but those qubits are not connected.
- Testing: check the gates the tool added, not only the gates you wrote. A SWAP is a two-qubit gate too.
- On IBM hardware forgetting the final layout gave a wrong answer (distance 0.49); a good layout mattered more than routing.

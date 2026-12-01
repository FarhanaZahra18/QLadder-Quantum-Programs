# L2-13 · Quantum teleportation

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.3 Protocols |
| Concept | Move a quantum state using a Bell pair + 2 classical bits |
| Qubits | 3 |
| Prerequisites | L2-10, L2-12, L1-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Alice has an unknown state \|ψ⟩ (qubit 0). She shares a Bell pair with Bob (qubits 1 and 2).

1. **Alice** does a Bell measurement (L2-10) on qubits 0 and 1 and gets two bits, m0 and m1.
2. She **sends the two bits** to Bob over an ordinary channel.
3. **Bob** fixes his qubit: X if m1 = 1, then Z if m0 = 1. Qubit 2 is now \|ψ⟩.

```
q0 (ψ)  ── prep ──────────●── H ── M ═══════════╗ m0
q1 (Alice) ── H ──●──────X────── M ═════╗       ║ m1
q2 (Bob) ─────────X─────────────────── X(m1) ── Z(m0) ── |ψ⟩
```

Key points:
- Nothing quantum travels: only 2 classical bits. That's why it can't go faster than light.
- Alice's copy is destroyed by her measurement, so the no-cloning theorem (L2-12) holds.
- Alice's two bits are **uniformly random** (25% each), so they reveal nothing about \|ψ⟩ on their own.

**How we check it:** after teleporting, Bob applies the *inverse* of the preparation. If \|ψ⟩ arrived intact, he reads **0 on every shot**. Tested on 6 different states.

## Expected output
```
         ┌───────┐┌────────┐ ░            ░      ┌───┐┌─┐ ░                                                                                     
    q_0: ┤ Ry(1) ├┤ P(0.5) ├─░────────────░───■──┤ H ├┤M├─░─────────────────────────────────────────────────────────────────────────────────────
         └───────┘└────────┘ ░ ┌───┐      ░ ┌─┴─┐└┬─┬┘└╥┘ ░                                                                                     
    q_1: ────────────────────░─┤ H ├──■───░─┤ X ├─┤M├──╫──░─────────────────────────────────────────────────────────────────────────────────────
                             ░ └───┘┌─┴─┐ ░ └───┘ └╥┘  ║  ░     ┌──────    ┌───┐ ───────┐     ┌──────    ┌───┐ ───────┐ ┌─────────┐┌────────┐┌─┐
    q_2: ────────────────────░──────┤ X ├─░────────╫───╫──░─────┤ If-0  ───┤ X ├  End-0 ├─────┤ If-0  ───┤ Z ├  End-0 ├─┤ P(-0.5) ├┤ Ry(-1) ├┤M├
                             ░      └───┘ ░        ║   ║  ░     └──╥───    └───┘ ───────┘     └──╥───    └───┘ ───────┘ └─────────┘└────────┘└╥┘
                                                   ║   ║    ┌──────╨──────┐               ┌──────╨──────┐                                     ║ 
alice: 2/══════════════════════════════════════════╩═══╩════╡ alice_1=0x1 ╞═══════════════╡ alice_0=0x1 ╞═════════════════════════════════════╬═
                                                   1   0    └─────────────┘               └─────────────┘                                     ║ 
  bob: 1/═════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════════╩═
                                                                                                                                              0 
teleport RY(0.00) P(0.00):  Bob's check {'0': 1000}   Alice's bits m0m1 {'11': 244, '00': 234, '10': 251, '01': 271}
teleport RY(3.14) P(0.00):  Bob's check {'0': 1000}   Alice's bits m0m1 {'11': 244, '00': 234, '10': 251, '01': 271}
teleport RY(1.57) P(0.00):  Bob's check {'0': 1000}   Alice's bits m0m1 {'11': 244, '00': 234, '10': 251, '01': 271}
teleport RY(1.00) P(0.50):  Bob's check {'0': 1000}   Alice's bits m0m1 {'11': 244, '00': 234, '10': 251, '01': 271}
teleport RY(2.20) P(-1.30):  Bob's check {'0': 1000}   Alice's bits m0m1 {'11': 244, '00': 234, '10': 251, '01': 271}
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_13_quantum_teleportation/qiskit_impl.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 5 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L2_13_hardware.py`.

| Teleported state | P(Bob reads 0) after undoing it | Alice's bits: max deviation from 1/4 |
|---|---|---|
| zero | 0.960 | 0.012 |
| one | 0.957 | 0.013 |
| plus | 0.959 | 0.014 |
| generic | 0.963 | 0.026 |
| generic2 | 0.955 | 0.007 |

Real mid-circuit measurements with classical feed-forward. Ideal: 1 and 0. The ~4 % loss comes mostly from the mid-circuit measurements.

```
python levels/L2_multi_qubit_entanglement/L2_13_quantum_teleportation/hardware.py
```

## Framework differences: mid-circuit measurement and classical control
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Measure mid-circuit | `qc.measure(0, creg[0])` | `m0 = qml.measure(0)` | `cirq.measure(q0, key="m0")` |
| "If bit is 1, apply gate" | `with qc.if_test((creg[1], 1)): qc.x(2)` | `qml.cond(m1, qml.PauliX)(wires=2)` | `cirq.X(q2).with_classical_controls("m1")` |
| Simulator | **Qiskit Aer `SamplerV2`** | `default.qubit` | `cirq.Simulator` |

⚠️ Qiskit's built-in `StatevectorSampler` **can't run `if_test`** ("cannot handle ControlFlowOp", checked in qiskit 2.6.2). Use `qiskit_aer.primitives.SamplerV2`.

## Buggy variant
`buggy/*_swapped_corrections.py`: Bob's X and Z are wired to the wrong bits (X on m0, Z on m1).
It works whenever m0 = m1 and fails otherwise, so about **half the shots fail**: an *intermittent* bug. A test with too few shots, or only lucky seeds, might miss it; our test uses 300 shots on 6 states.

## Exercise
Remove Bob's corrections entirely. What does Bob's check show now? Why is it exactly 50% for some states?

## What I learned
- Move a quantum state using a Bell pair + 2 classical bits.
- Bug to watch for: Bob's X and Z are wired to the wrong bits (X on m0, Z on m1).
- On IBM hardware teleportation worked with real mid-circuit measurements; the ~4 % loss came mostly from those measurements.

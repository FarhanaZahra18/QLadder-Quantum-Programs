# L9-13 · GHZ sensing: standard vs Heisenberg limit

| | |
|---|---|
| Level | L9 Quantum information tools · 9.5 Metrology |
| Concept | Entangled probes collect phase N times faster: quantum Fisher information N² instead of N |
| Qubits | 1–4 |
| Prerequisites | L2-08, L9-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Every qubit picks up the same phase RZ(φ).

- **Product probe:** N separate Ramsey qubits. Fisher information N, so δφ = 1/√N (standard quantum limit).
- **GHZ probe:** (|0…0⟩ + |1…1⟩)/√2 collects a relative phase Nφ. Undo the CNOT chain, H, read q0: P(0) = cos²(Nφ/2). Fisher information N², so δφ = 1/N (Heisenberg limit).

| N | F_Q product | F_Q GHZ | F_C of GHZ readout | δφ product | δφ GHZ |
|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 1 | 1 |
| 2 | 2 | 4 | 4 | 0.71 | 0.50 |
| 3 | 3 | 9 | 9 | 0.58 | 0.33 |
| 4 | 4 | 16 | 16 | 0.50 | 0.25 |

F_Q = 4(⟨∂ψ|∂ψ⟩ − |⟨ψ|∂ψ⟩|²) from the simulated state; F_C = Σ (∂pₖ)²/pₖ from the readout. Both readouts reach their state's quantum limit.

## Expected output
```

        ┌───┐     ┌─────────┐                                     ┌───┐ ░ ┌─┐»
   q_0: ┤ H ├──■──┤ Rz(0.3) ├──────────────────────────────────■──┤ H ├─░─┤M├»
        └───┘┌─┴─┐└─────────┘┌─────────┐                     ┌─┴─┐└───┘ ░ └╥┘»
   q_1: ─────┤ X ├─────■─────┤ Rz(0.3) ├──────────────────■──┤ X ├──────░──╫─»
             └───┘   ┌─┴─┐   └─────────┘┌─────────┐     ┌─┴─┐└───┘      ░  ║ »
   q_2: ─────────────┤ X ├────────■─────┤ Rz(0.3) ├──■──┤ X ├───────────░──╫─»
                     └───┘      ┌─┴─┐   ├─────────┤┌─┴─┐└───┘           ░  ║ »
   q_3: ────────────────────────┤ X ├───┤ Rz(0.3) ├┤ X ├────────────────░──╫─»
                                └───┘   └─────────┘└───┘                ░  ║ »
meas: 4/═══════════════════════════════════════════════════════════════════╩═»
                                                                           0 »
«                 
«   q_0: ─────────
«        ┌─┐      
«   q_1: ┤M├──────
«        └╥┘┌─┐   
«   q_2: ─╫─┤M├───
«         ║ └╥┘┌─┐
«   q_3: ─╫──╫─┤M├
«         ║  ║ └╥┘
«meas: 4/═╩══╩══╩═
«         1  2  3 
 N  F_Q product  F_Q GHZ  F_C GHZ readout  dphi product  dphi GHZ
 1       1.0000   1.0000           1.0000        1.0000    1.0000
 2       2.0000   4.0000           4.0000        0.7071    0.5000
 3       3.0000   9.0000           9.0000        0.5774    0.3333
 4       4.0000  16.0000          16.0000        0.5000    0.2500
GHZ fringe P(q0 = 0), N = 4: [1.   0.75 0.25 0.   0.25 0.75 1.   0.75 0.25 0.   0.25 0.75 1.  ]

```

## Run it
```
python levels/L9_quantum_information_tools/L9_13_ghz_sensing/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| State | `Statevector(qc.reverse_bits())` | `qml.state()` | `Simulator().simulate(...).final_state_vector` |
| q0 readout | `Statevector(qc).probabilities([0])` | `qml.probs(wires=0)` | marginal of \|ψ\|² |

Fisher information is computed by central differences (step 10⁻⁵) in all three.

## Buggy variant
`buggy/*_phase_misses_qubit_0.py`: the phase loop starts at qubit 1, so only N − 1 qubits sense the field.

| Test | Catches the bug? |
|---|---|
| GHZ beats product (N = 3, 4) | **no** |
| readout reaches F_Q | **no** |
| fringe at φ = 0 | **no** |
| F_Q = N² | **yes**: (N − 1)² |
| one-qubit Ramsey | **yes**: F = 0 |
| fringe period 2π/N | **yes** |

**Testing lesson:** "entanglement helps" is a weak property. Check the exact scaling, and include the N = 1 case, which an off-by-one loop breaks completely.

## Exercise
Add dephasing with the same rate on every qubit. Predict how the GHZ coherence decays compared with one qubit, and whether GHZ still wins for long times.

## What I learned
- Entangled probes collect phase N times faster: quantum Fisher information N² instead of N.
- Bug to watch for: the phase loop starts at qubit 1, so only N − 1 qubits sense the field.
- Testing: "entanglement helps" is a weak property. Check the exact scaling, and include the N = 1 case, which an off-by-one loop breaks completely.

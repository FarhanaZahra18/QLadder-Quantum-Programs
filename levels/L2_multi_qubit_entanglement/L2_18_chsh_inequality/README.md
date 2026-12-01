# L2-18 · CHSH inequality test

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.3 Protocols |
| Concept | Entanglement beats every classical explanation |
| Qubits | 2 |
| Prerequisites | L2-06, L1-08 |
| Frameworks | Qiskit · PennyLane · Cirq |

## The game
Alice and Bob each get one of two measurement settings and answer ±1. From many rounds, compute

**S = E(a,b) − E(a,b′) + E(a′,b) + E(a′,b′)**, where E is the average of (Alice's answer × Bob's answer).

| Who's playing | Best possible S |
|---|---|
| Any classical strategy (pre-agreed answers, shared randomness, "hidden variables") | **2** |
| Quantum: a shared Bell pair \|Φ+⟩ | **2√2 ≈ 2.83** (Tsirelson bound) |

**Why classical can't beat 2:** `best_classical_s()` simply tries all 16 deterministic strategies (each party picks ±1 for each setting). None exceeds 2, and shared randomness just averages them.

**Quantum:** measuring \|Φ+⟩ along angles a and b in the X–Z plane gives E(a, b) = **cos(a − b)**. With a = 0, a′ = π/2, b = π/4, b′ = 3π/4:
S = cos(π/4) + cos(π/4) + cos(π/4) + cos(π/4) = 4 · 0.707 = **2√2**.

This "Bell violation" is how we know nature isn't classical (2022 Nobel Prize, Aspect, Clauser, Zeilinger). E91 (L2-17) uses it to detect eavesdroppers.

![CHSH value vs angle](chsh.png)

## Expected output
```
     ┌───┐      ┌───────┐  
q_0: ┤ H ├──■───┤ Ry(0) ├──
     └───┘┌─┴─┐┌┴───────┴─┐
q_1: ─────┤ X ├┤ Ry(-π/4) ├
          └───┘└──────────┘
Best classical strategy:    S = 2
Quantum, exact:             S = 2.8284   (2*sqrt(2) = 2.8284)
Quantum, 2000 shots/pair:   S = 2.8000
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_18_chsh_inequality/qiskit_impl.py
python levels/L2_multi_qubit_entanglement/L2_18_chsh_inequality/plot_chsh.py
```

## Real hardware
Run on **ibm_kingston** (IBM Heron r2) on 2026-11-20, job `dc03mf5hdvas73bitap0`, 4 circuits × 4096 shots. Counts: `hardware_counts.json` · analysis: `hardware.py` · tests: `test_L2_18_hardware.py`.

| E(a,b) | E(a,b') | E(a',b) | E(a',b') | S | Classical limit | Quantum maximum |
|---|---|---|---|---|---|---|
| 0.682 | -0.650 | 0.674 | 0.660 | **2.666** | 2 | 2.828 |

S is well above 2: the real device violates the CHSH inequality. Noise keeps it below 2√2.

```
python levels/L2_multi_qubit_entanglement/L2_18_chsh_inequality/hardware.py
```

## Framework differences: exact expectation values
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| ⟨Z⊗Z⟩ | `Statevector.expectation_value(SparsePauliOp("ZZ"))` | `qml.expval(qml.PauliZ(0) @ qml.PauliZ(1))` | `Simulator().simulate_expectation_values(c, [Z(q0)*Z(q1)])` |

`"ZZ"` is symmetric, so Qiskit's bit order doesn't matter here; for `"ZI"` it would.

## Buggy variant
`buggy/*_wrong_angle_set.py`: Bob's second angle has the wrong sign (−π/4 instead of 3π/4). The four terms cancel and **S = 0**: a maximally entangled state "fails" the test. A bad experiment can hide real entanglement.

## Exercise
Use \|Ψ−⟩ instead of \|Φ+⟩ (see L2-07). What's E(a, b) now, and which angles give S = −2√2?

## What I learned
- Entanglement beats every classical explanation.
- Bug to watch for: Bob's second angle has the wrong sign (−π/4 instead of 3π/4).
- On IBM hardware S = 2.67: well above the classical limit 2, below the ideal 2.83 because of noise.

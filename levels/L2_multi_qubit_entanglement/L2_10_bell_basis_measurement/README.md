# L2-10 · Bell basis measurement

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.2 Entangled states |
| Concept | Measure *which* Bell state you have, in one shot |
| Qubits | 2 |
| Prerequisites | L2-07 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Hardware only measures 0s and 1s. To ask "which of the four Bell states is this?", **undo the preparation in reverse order**, then measure:

```
make a Bell state:      |xy> ── H(q0) ── CNOT ── Bell state
measure in Bell basis:  Bell state ── CNOT ── H(q0) ── measure → xy
```

| Bell state | Result (qubit 0 first) |
|---|---|
| Φ+ | 00 |
| Ψ+ | 01 |
| Φ− | 10 |
| Ψ− | 11 |

Each state gives **one definite result, every shot**, so a single shot identifies it. Compare L2-07, where one Z-basis measurement could only tell Φ from Ψ.

This is the key step of **teleportation** (L2-13) and **entanglement swapping** (L2-15).

## Expected output
```
        ┌───┐┌───┐      ░      ┌───┐ ░ ┌─┐   
   q_0: ┤ X ├┤ H ├──■───░───■──┤ H ├─░─┤M├───
        ├───┤└───┘┌─┴─┐ ░ ┌─┴─┐└───┘ ░ └╥┘┌─┐
   q_1: ┤ X ├─────┤ X ├─░─┤ X ├──────░──╫─┤M├
        └───┘     └───┘ ░ └───┘      ░  ║ └╥┘
meas: 2/════════════════════════════════╩══╩═
                                        0  1 
phi_plus   -> counts {'00': 100}  -> identified as phi_plus
psi_plus   -> counts {'01': 100}  -> identified as psi_plus
phi_minus  -> counts {'10': 100}  -> identified as phi_minus
psi_minus  -> counts {'11': 100}  -> identified as psi_minus
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_10_bell_basis_measurement/qiskit_impl.py
```

## Framework differences
Same two gates everywhere. Remember Qiskit's reversed bitstrings: Φ− shows up as "01" in Qiskit's raw counts but means qubit 0 = 1, qubit 1 = 0. Here everything is converted to qubit-0-first.

## Buggy variant
`buggy/*_wrong_order.py`: H then CNOT instead of CNOT then H. Undoing a sequence means reversing its order, like taking off your shoes before your socks. The wrong order gives random results, and one shot can no longer identify the state.

## Exercise
Feed the Bell measurement a non-Bell state, e.g. \|00⟩. What results do you get? Why are they random?

## What I learned
- Measure *which* Bell state you have, in one shot.
- Bug to watch for: H then CNOT instead of CNOT then H. Undoing a sequence means reversing its order, like taking off your shoes before your socks.

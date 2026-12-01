# L2-14 · Superdense coding

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.3 Protocols |
| Concept | Send 2 classical bits with 1 qubit (using shared entanglement) |
| Qubits | 2 |
| Prerequisites | L2-07, L2-10 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Alice and Bob share a Bell pair in advance (Alice holds qubit 0, Bob qubit 1).

1. **Alice encodes** a 2-bit message by acting on **her qubit only**:

   | Message m0 m1 | Alice applies | Bell state it makes |
   |---|---|---|
   | 00 | nothing | Φ+ |
   | 01 | X | Ψ+ |
   | 10 | Z | Φ− |
   | 11 | X then Z | Ψ− |

2. She **sends her one qubit** to Bob.
3. **Bob** does a Bell measurement (L2-10) on both qubits and reads the message, every time.

**2 bits for 1 qubit.** Normally one qubit can carry at most one classical bit. Superdense coding beats that because Bob already holds the other half of the entanglement.

**Teleportation vs superdense coding:**

| | Sends | Uses |
|---|---|---|
| Teleportation (L2-13) | 1 qubit's state | 1 Bell pair + 2 classical bits |
| Superdense coding | 2 classical bits | 1 Bell pair + 1 qubit |

## Expected output
```
        ┌───┐      ░ ┌───┐┌───┐ ░      ┌───┐ ░ ┌─┐   
   q_0: ┤ H ├──■───░─┤ X ├┤ Z ├─░───■──┤ H ├─░─┤M├───
        └───┘┌─┴─┐ ░ └───┘└───┘ ░ ┌─┴─┐└───┘ ░ └╥┘┌─┐
   q_1: ─────┤ X ├─░────────────░─┤ X ├──────░──╫─┤M├
             └───┘ ░            ░ └───┘      ░  ║ └╥┘
meas: 2/════════════════════════════════════════╩══╩═
                                                0  1 
Alice sends 00 -> Bob receives {'00': 100}
Alice sends 01 -> Bob receives {'01': 100}
Alice sends 10 -> Bob receives {'10': 100}
Alice sends 11 -> Bob receives {'11': 100}
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_14_superdense_coding/qiskit_impl.py
```

## Framework differences
Same gates everywhere. Because results are converted to qubit-0-first, Bob's bitstring *is* the message. In Qiskit's raw output, "01" and "10" would appear reversed.

## Buggy variant
`buggy/*_swapped_encoding.py`: Alice's encoding table is swapped (X for m0, Z for m1).
"00" and "11" still arrive correctly, because they're symmetric. Only "01" and "10" come out swapped. Testing just "00" and "11" would miss it; testing **all four** messages catches it.

## Exercise
What happens if Bob only measures his own qubit, without Alice's? Can he learn anything about the message?

## What I learned
- Send 2 classical bits with 1 qubit (using shared entanglement).
- Bug to watch for: Alice's encoding table is swapped (X for m0, Z for m1).

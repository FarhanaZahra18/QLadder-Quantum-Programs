# L2-15 · Entanglement swapping

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.3 Protocols |
| Concept | Entangle two qubits that never interacted |
| Qubits | 4 |
| Prerequisites | L2-13 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
```
 q0 ══ q1         q2 ══ q3        two separate Bell pairs
         \       /
     Bell measurement             middle station measures q1, q2 → bits ma, mb
                                  fix q3: X if mb, Z if ma
 q0 ═══════════════════ q3        now q0 and q3 are a Bell pair
```

**No gate ever acts on both q0 and q3**, yet they end up maximally entangled. It's teleportation (L2-13) applied to half of a Bell pair: the middle station "teleports" q1's entanglement onto q3.

**How we check it:** undo a Bell pair on (q0, q3) (CNOT then H, as in L2-10) and measure: **00 on every shot**.

**Without the corrections**, q0 and q3 are still entangled, but in a random one of the four Bell states. The check result then equals the middle station's bits. The corrections just tell Bob which Bell state he has and turn it into Φ+.

This is the core of **quantum repeaters** (L12): chain swaps to stretch entanglement over long distances, one hop at a time.

## Expected output
```
       ┌───┐      ░               ░                                                          ░      ┌───┐┌─┐
  q_0: ┤ H ├──■───░───────────────░──────────────────────────────────────────────────────────░───■──┤ H ├┤M├
       └───┘┌─┴─┐ ░      ┌───┐┌─┐ ░                                                          ░   │  └───┘└╥┘
  q_1: ─────┤ X ├─░───■──┤ H ├┤M├─░──────────────────────────────────────────────────────────░───┼────────╫─
       ┌───┐└───┘ ░ ┌─┴─┐└┬─┬┘└╥┘ ░                                                          ░   │        ║ 
  q_2: ┤ H ├──■───░─┤ X ├─┤M├──╫──░──────────────────────────────────────────────────────────░───┼────────╫─
       └───┘┌─┴─┐ ░ └───┘ └╥┘  ║  ░    ┌──────   ┌───┐ ───────┐    ┌──────   ┌───┐ ───────┐  ░ ┌─┴─┐ ┌─┐  ║ 
  q_3: ─────┤ X ├─░────────╫───╫──░────┤ If-0  ──┤ X ├  End-0 ├────┤ If-0  ──┤ Z ├  End-0 ├──░─┤ X ├─┤M├──╫─
            └───┘ ░        ║   ║  ░    └──╥───   └───┘ ───────┘    └──╥───   └───┘ ───────┘  ░ └───┘ └╥┘  ║ 
                           ║   ║    ┌─────╨─────┐               ┌─────╨─────┐                         ║   ║ 
mid: 2/════════════════════╩═══╩════╡ mid_1=0x1 ╞═══════════════╡ mid_0=0x1 ╞═════════════════════════╬═══╬═
                           1   0    └───────────┘               └───────────┘                         ║   ║ 
chk: 2/═══════════════════════════════════════════════════════════════════════════════════════════════╩═══╩═
                                                                                                      1   0 
With corrections:    check (q0 q3) = {'00': 1000}   middle station bits = {'11': 244, '00': 234, '10': 251, '01': 271}
Without corrections: check (q0 q3) = {'11': 260, '01': 253, '00': 243, '10': 244}  <- a random Bell state each time
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_15_entanglement_swapping/qiskit_impl.py
```

## Framework differences
Same as teleportation (L2-13): Qiskit needs **Aer's `SamplerV2`** for the `if_test` corrections; PennyLane uses `qml.measure` + `qml.cond`; Cirq uses `.with_classical_controls()`.

## Buggy variant
`buggy/*_wrong_pair.py`: the middle station does its Bell measurement on q0 and q2 instead of q1 and q2 (the qubits it actually holds). Then **q1 and q3** get entangled instead of q0 and q3, so the (q0, q3) check is random.

Note: putting the corrections on q0 instead of q3 would *not* be a bug: on a Bell pair, X or Z on either end has the same effect.

## Exercise
Chain it: with three Bell pairs (q0-q1, q2-q3, q4-q5), swap twice to entangle q0 and q5. How many classical bits must be sent?

## What I learned
- Entangle two qubits that never interacted.
- Bug to watch for: the middle station does its Bell measurement on q0 and q2 instead of q1 and q2 (the qubits it actually holds).

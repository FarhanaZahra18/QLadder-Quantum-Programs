# L2-19 · GHZ game (Mermin)

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.3 Protocols (capstone of L2) |
| Concept | Entanglement wins a game that classical players can't |
| Qubits | 3 |
| Prerequisites | L2-08, L1-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## The game
Three players, who can't communicate, each get one bit (r, s, t). The referee only asks questions where **r ⊕ s ⊕ t = 0**: 000, 011, 101 or 110.
Each player answers one bit (a, b, c). They **win** if

**a ⊕ b ⊕ c = r ∨ s ∨ t**

(answers must have even parity for 000, odd parity for the other three).

| Strategy | Win rate |
|---|---|
| Best classical (all 64 deterministic strategies tried in `best_classical_win_rate()`) | **75%** |
| Quantum: share a GHZ state (L2-08); input 0 → measure X, input 1 → measure Y | **100%** |

**Why quantum always wins:** the GHZ state satisfies XXX = +1 and XYY = YXY = YYX = −1 exactly. Those are precisely the parities the game demands. Classically, multiplying the four conditions gives a contradiction, so at least one question must be lost.

Each player's own answer is still a fair coin flip; only the combination is guaranteed. This is "GHZ nonlocality": a Bell-type test that wins **every single round**, not just on average like CHSH (L2-18).

## Expected output
```
        ┌───┐           ░  ┌───┐       ░ ┌─┐      
   q_0: ┤ H ├──■────────░──┤ H ├───────░─┤M├──────
        └───┘┌─┴─┐      ░ ┌┴───┴┐┌───┐ ░ └╥┘┌─┐   
   q_1: ─────┤ X ├──■───░─┤ Sdg ├┤ H ├─░──╫─┤M├───
             └───┘┌─┴─┐ ░ ├─────┤├───┤ ░  ║ └╥┘┌─┐
   q_2: ──────────┤ X ├─░─┤ Sdg ├┤ H ├─░──╫──╫─┤M├
                  └───┘ ░ └─────┘└───┘ ░  ║  ║ └╥┘
meas: 3/══════════════════════════════════╩══╩══╩═
                                          0  1  2 
Best classical win rate: 75%
  question 000 -> answers {'011': 124, '110': 117, '101': 127, '000': 132}  all win? True
  question 011 -> answers {'111': 124, '010': 117, '001': 127, '100': 132}  all win? True
  question 101 -> answers {'111': 124, '010': 117, '001': 127, '100': 132}  all win? True
  question 110 -> answers {'111': 124, '010': 117, '001': 127, '100': 132}  all win? True
Quantum win rate: 100%
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_19_ghz_game/qiskit_impl.py
```

## Framework differences
Measuring Y = S† then H (L1-12): Qiskit `qc.sdg(q)`, PennyLane `qml.adjoint(qml.S)`, Cirq `cirq.S(q) ** -1`.
Win/lose only depends on parity, which is the same in any bit order, so Qiskit's reversed bitstrings don't matter here.
`common.py` has the rules, the referee and the classical brute force.

## Buggy variant
`buggy/*_inverted_basis_choice.py`: the input-to-basis mapping is inverted (Y on input 0, X on input 1). The GHZ state has no fixed parity for those products, so every question becomes a coin flip: win rate **~50%**, worse than classical.

## A bug no test can catch (equivalent mutant)
Using **S instead of S†** for the Y measurement measures −Y instead of Y. In this game it changes **nothing**: every question has either zero or two Y measurements, and two sign flips cancel ((−1)² = +1). The win rate stays 100%.
In mutation testing this is called an **equivalent mutant**: a code change that behaves identically for every possible input of *this* program, so no test can ever detect it. (The same slip *is* caught in L1-12, where a single Y measurement is checked.)

## Exercise
Play the game with a Bell-free strategy: all three players always answer 0. Which questions do they win?

## What I learned
- Entanglement wins a game that classical players can't.
- Bug to watch for: the input-to-basis mapping is inverted (Y on input 0, X on input 1).

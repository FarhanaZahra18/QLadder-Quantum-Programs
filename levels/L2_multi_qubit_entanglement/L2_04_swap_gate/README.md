# L2-04 · SWAP gate

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.1 Multi-qubit gates |
| Concept | Exchange two qubits; SWAP = 3 CNOTs |
| Qubits | 2 |
| Prerequisites | L2-02 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
SWAP exchanges the states of two qubits: \|01⟩ ↔ \|10⟩, while \|00⟩ and \|11⟩ stay. It moves **any** state, even a superposition: \|+⟩\|0⟩ → \|0⟩\|+⟩.

**SWAP = 3 CNOTs**, with the middle one pointing the other way:
```
q0 ──●──X──●──
     │  │  │
q1 ──X──●──X──
```
This is the classic XOR-swap trick (a ^= b; b ^= a; a ^= b) done with qubits.

**Why it matters:** on real chips, qubits can only interact with their neighbours. To run a CNOT between distant qubits, the compiler moves them next to each other with SWAPs, and each SWAP costs **3 CNOTs**. That's one reason real circuits get much deeper than what you wrote (see L7 routing).

## Expected output
```
          ┌───┐     
q_0: ──■──┤ X ├──■──
     ┌─┴─┐└─┬─┘┌─┴─┐
q_1: ┤ X ├──■──┤ X ├
     └───┘     └───┘
SWAP matrix (qubit 0 first):
 [[1. 0. 0. 0.]
 [0. 0. 1. 0.]
 [0. 1. 0. 0.]
 [0. 0. 0. 1.]]
3 CNOTs == SWAP? True
|+>|0> after SWAP: [0.707+0.j 0.707+0.j 0.   +0.j 0.   +0.j]   = |0>|+>
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_04_swap_gate/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| SWAP | `qc.swap(0, 1)` | `qml.SWAP(wires=[0, 1])` | `cirq.SWAP(a, b)` |
| Drawn as | ✕ on both qubits | | × on both qubits |

## Buggy variant
`buggy/*_same_direction_cnots.py`: all three CNOTs point the same way (a copy-paste slip). Three identical CNOTs cancel down to **one** CNOT, not a SWAP. Input \|01⟩ should become \|10⟩ but stays \|01⟩.

## Exercise
Is SWAP symmetric, i.e. is SWAP(0,1) the same as SWAP(1,0)? What about the 3-CNOT version if you start with CNOT(1→0) instead?

## What I learned
- Exchange two qubits; SWAP = 3 CNOTs.
- Bug to watch for: all three CNOTs point the same way (a copy-paste slip). Three identical CNOTs cancel down to one CNOT, not a SWAP.

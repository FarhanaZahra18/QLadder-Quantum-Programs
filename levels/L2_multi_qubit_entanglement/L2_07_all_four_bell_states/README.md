# L2-07 · All four Bell states

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.2 Entangled states |
| Concept | The Bell basis; telling ± apart with X-basis measurement |
| Qubits | 2 |
| Prerequisites | L2-06, L1-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Start from \|x y⟩, then the same H + CNOT as L2-06:

| x y | State | Formula (qubit 0 first) | Z-basis counts | X-basis counts |
|---|---|---|---|---|
| 00 | Φ+ | (\|00⟩ + \|11⟩)/√2 | 00, 11 (agree) | 00, 11 |
| 01 | Ψ+ | (\|01⟩ + \|10⟩)/√2 | 01, 10 (disagree) | 00, 11 |
| 10 | Φ− | (\|00⟩ − \|11⟩)/√2 | 00, 11 (agree) | **01, 10** |
| 11 | Ψ− | (\|01⟩ − \|10⟩)/√2 | 01, 10 (disagree) | **01, 10** |

- **y** decides whether the qubits *agree* (Φ) or *disagree* (Ψ). You see this in normal Z counts.
- **x** decides the *sign*. Φ+ and Φ− give **identical** Z counts; only the X basis tells them apart (the same idea as L1-05 and L1-12).

Together, Z-basis and X-basis results identify all four. The four states are orthonormal, so they form a basis (the **Bell basis**), used in teleportation and superdense coding (L2-13, L2-14).

## Expected output
```
     ┌───┐ ░ ┌───┐     
q_0: ┤ X ├─░─┤ H ├──■──
     ├───┤ ░ └───┘┌─┴─┐
q_1: ┤ X ├─░──────┤ X ├
     └───┘ ░      └───┘
phi_plus   sv=[0.707+0.j 0.   +0.j 0.   +0.j 0.707+0.j]  Z counts={'11': 497, '00': 503}  X counts={'11': 497, '00': 503}
psi_plus   sv=[0.   +0.j 0.707+0.j 0.707+0.j 0.   +0.j]  Z counts={'01': 497, '10': 503}  X counts={'11': 497, '00': 503}
phi_minus  sv=[ 0.707+0.j  0.   +0.j  0.   +0.j -0.707+0.j]  Z counts={'11': 497, '00': 503}  X counts={'01': 497, '10': 503}
psi_minus  sv=[ 0.   +0.j  0.707+0.j -0.707+0.j  0.   +0.j]  Z counts={'01': 497, '10': 503}  X counts={'01': 497, '10': 503}
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_07_all_four_bell_states/qiskit_impl.py
```

## Framework differences
Same circuit everywhere. Qiskit's raw bitstrings are reversed, so for Ψ± "01" in Qiskit's own output means qubit 0 = 1, qubit 1 = 0. All counts here are converted to qubit-0-first.

## Buggy variant
`buggy/*_wrong_prep.py`: Φ− is prepared with flags (0, 1) instead of (1, 0), so X goes on the wrong qubit. "phi_minus" silently comes out as Ψ+. The statevector test catches it.

## Exercise
Ψ− is the only Bell state that picks up a minus sign when you SWAP the two qubits. Check this with the SWAP gate from L2-04.

## What I learned
- The Bell basis; telling ± apart with X-basis measurement.
- Bug to watch for: Φ− is prepared with flags (0, 1) instead of (1, 0), so X goes on the wrong qubit. "phi_minus" silently comes out as Ψ+.

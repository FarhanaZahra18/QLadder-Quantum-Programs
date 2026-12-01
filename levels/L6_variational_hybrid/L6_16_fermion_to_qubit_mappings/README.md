# L6-16 · Fermion-to-qubit mappings

| | |
|---|---|
| Level | L6 Variational & hybrid · 6.4 Simulation |
| Concept | Jordan–Wigner and Bravyi–Kitaev: turn fermion operators into Pauli strings |
| Qubits | 4 (one per fermionic mode) |
| Prerequisites | L6-01 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
4 fermionic modes on a ring (mode j = qubit j):

H = −t·Σ (aᵢ†aⱼ + aⱼ†aᵢ) over bonds 0-1, 1-2, 2-3, **3-0**  +  U·(n₀n₁ + n₂n₃)  +  Σ εⱼnⱼ   (t = 1, U = 2)

Fermion operators **anticommute**: {aᵢ, aⱼ†} = δᵢⱼ. Qubit operators on different qubits commute, so a mapping must add signs.

| Mapping | aⱼ† | Holds in qubit j |
|---|---|---|
| Jordan–Wigner | Z₀…Zⱼ₋₁ · (Xⱼ − iYⱼ)/2 | occupation nⱼ |
| Bravyi–Kitaev | (X_U·Xⱼ·Z_P − i·X_U·Yⱼ·Z_ρ)/2 (update, parity and ρ sets; Seeley et al., 2012) | a partial sum of occupations, b = B·n mod 2 |

| Check | Result |
|---|---|
| reference | fermion operators built directly on \|n₀n₁n₂n₃⟩ with sign (−1)^(occupied modes before j), no Pauli algebra |
| spectrum of JW and BK Hamiltonians | equal to the fermionic spectrum, ring and chain |
| occupation states (JW: bits n; BK: bits B·n mod 2) | same energy in all three descriptions |
| largest Pauli weight | JW 4 (bond 3-0 gives XZZX, YZZY), BK 3 |

## Expected output
```

JW: 15 Pauli terms, largest weight 4 | spectrum = fermionic: True
BK: 15 Pauli terms, largest weight 3 | spectrum = fermionic: True
hopping 3 <-> 0 under JW: {'XZZX': -0.5, 'YZZY': -0.5} (the Z string covers modes 1 and 2)
lowest 4 energies: [-2.21286 -2.07067 -1.26104 -0.2988 ]
occupation | BK bits | E (JW)   | E (BK)   | E (fermionic)
1100       | 1000    | +2.10000 | +2.10000 | +2.10000
1010       | 1110    | +0.40000 | +0.40000 | +0.40000
0110       | 0110    | -0.10000 | -0.10000 | -0.10000
1001       | 1100    | -0.10000 | -0.10000 | -0.10000
1110       | 1011    | +2.20000 | +2.20000 | +2.20000

```

## Run it
```
python levels/L6_variational_hybrid/L6_16_fermion_to_qubit_mappings/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Qubit Hamiltonian | `SparsePauliOp` (labels reversed) | `qml.Hamiltonian` | `cirq.PauliSum` |
| Matrix | `.to_matrix()` | `qml.matrix(H, wire_order=…)` | `.matrix(qubits)` |
| Built-in mappings | Qiskit Nature (not installed) | `qml.jordan_wigner`, `qml.bravyi_kitaev` (not used) | OpenFermion (not installed) |

## Buggy variant
`buggy/*_jw_z_string_missing.py`: the Jordan–Wigner Z string is dropped, so different modes no longer anticommute.

| Test | Catches the bug? |
|---|---|
| energies of occupation states | **no**: nⱼ = aⱼ†aⱼ doesn't need the string |
| spectrum on an open chain (bonds 0-1, 1-2, 2-3) | **no**: neighbouring strings cancel |
| spectrum on the ring (bond 3-0) | **yes**: ground energy −2.649 instead of −2.213 |
| anticommutation {aᵢ, aⱼ†} = δᵢⱼ | **yes** |

**Testing lesson:** simple cases (diagonal terms, nearest neighbours) hide missing fermionic signs. Test the defining algebra and a long-range term.

## Exercise
Map the hopping term a₀†a₂ + a₂†a₀ by hand with Jordan–Wigner. Which Pauli strings appear? Then check with `common.map_hamiltonian`.

## What I learned
- Jordan–Wigner and Bravyi–Kitaev: turn fermion operators into Pauli strings.
- Bug to watch for: the Jordan–Wigner Z string is dropped, so different modes no longer anticommute.
- Testing: simple cases (diagonal terms, nearest neighbours) hide missing fermionic signs. Test the defining algebra and a long-range term.

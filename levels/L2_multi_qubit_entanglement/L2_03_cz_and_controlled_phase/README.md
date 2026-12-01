# L2-03 · CZ and controlled phase

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.1 Multi-qubit gates |
| Concept | Phase on \|11⟩; CZ is symmetric; CNOT = H·CZ·H |
| Qubits | 2 |
| Prerequisites | L2-02, L1-07 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
| Gate | \|00⟩ | \|01⟩ | \|10⟩ | \|11⟩ |
|---|---|---|---|---|
| CZ | 1 | 1 | 1 | **−1** |
| CP(φ) | 1 | 1 | 1 | **e^(iφ)** |

Both only add a phase, so **measurement probabilities never change**: on basis states CZ looks like it does nothing.

**Fact 1: CZ is symmetric.** It only cares whether *both* qubits are 1, so CZ(0,1) = CZ(1,0). Unlike CNOT, there's no real "control" and "target".

**Fact 2: H·CZ·H = CNOT.** Put H on the target before and after CZ and you get a CNOT. (H turns Z into X, as in L1-09.)
This matters because many real quantum chips use CZ (not CNOT) as their native two-qubit gate, so the CNOTs you write often get compiled into exactly this.

## Expected output
```
CZ diagonal (|00>,|01>,|10>,|11>): [ 1.+0.j  1.+0.j  1.+0.j -1.+0.j]
CZ(0,1) == CZ(1,0)? True
CP(pi/2) diagonal: [1.+0.j 1.+0.j 1.+0.j 0.+1.j]
                  
q_0: ──────■──────
     ┌───┐ │ ┌───┐
q_1: ┤ H ├─■─┤ H ├
     └───┘   └───┘
H-CZ-H equals CNOT? True
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_03_cz_and_controlled_phase/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| CZ | `qc.cz(a, b)` | `qml.CZ(wires=[a, b])` | `cirq.CZ(a, b)` |
| CP(φ) | `qc.cp(phi, a, b)` | `qml.ControlledPhaseShift(phi, wires=[a, b])` | `cirq.CZPowGate(exponent=phi/pi)` |
| Matrix, qubit 0 first | `Operator(qc).reverse_qargs()` | `qml.matrix(fn, wire_order=[0, 1])` | `cirq.unitary(circuit)` |

Qiskit's `Operator` uses little-endian order too, so we call `reverse_qargs()` to compare matrices with the other two.

## Buggy variant
`buggy/*_cz_instead_of_cnot.py`: the H gates around the target are missing, so you get CZ where you meant CNOT. On basis inputs it never flips anything, and the "flip" you wanted silently becomes an invisible sign.

## Exercise
What is CP(π)? Compare `unitary("cp", phi=np.pi)` with `unitary("cz")`.

## What I learned
- Phase on |11⟩; CZ is symmetric; CNOT = H·CZ·H.
- Bug to watch for: the H gates around the target are missing, so you get CZ where you meant CNOT.

# L2-16 · BB84 quantum key distribution

| | |
|---|---|
| Level | L2 Multi-qubit & entanglement · 2.3 Protocols |
| Concept | Share a secret key; eavesdroppers leave fingerprints |
| Qubits | 1 per round |
| Prerequisites | L1-12, L2-12 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
**BB84** (Bennett & Brassard, 1984), for each of 2000 rounds:
1. **Alice** picks a random bit and a random basis: Z (\|0⟩/\|1⟩) or X (\|+⟩/\|−⟩), and sends that qubit.
2. **(Optional) Eve** intercepts: measures in a random basis and re-sends what she saw.
3. **Bob** measures in a random basis.

Afterwards Alice and Bob publicly compare **bases** (never bits) and keep only rounds where the bases matched: the **sifted key**, about 50% of rounds.

| | Sifted key | QBER (error rate) |
|---|---|---|
| No Eve | ~1000 bits, identical | **0%** |
| Eve intercepts | ~1000 bits | **~25%** |

**Why Eve gets caught:** she has to guess the basis. Half the time she guesses wrong, her measurement disturbs the qubit, and Bob then gets a wrong bit half of those times: ½ × ½ = **25% errors**. She can't avoid this by copying the qubit first, because of no-cloning (L2-12). Alice and Bob compare a sample of key bits; if the error rate is high they throw the key away.

## Expected output
```
       ┌───┐┌───┐┌─┐┌───┐┌─┐
    q: ┤ X ├┤ H ├┤M├┤ H ├┤M├
       └───┘└───┘└╥┘└───┘└╥┘
eve: 1/═══════════╩═══════╬═
                  0       ║ 
bob: 1/═══════════════════╩═
                          0 
Eve OFF: sifted 991 of 2000 bits (50%), QBER = 0.0%,  first 16 bits A=1111001101101110 B=1111001101101110
Eve ON : sifted 991 of 2000 bits (50%), QBER = 25.2%,  first 16 bits A=1111001101101110 B=1111000001101110
```

## Run it
```
python levels/L2_multi_qubit_entanglement/L2_16_bb84_key_distribution/qiskit_impl.py
```

## How the code is organised
- `common.py`: the protocol (random choices, sifting, error rate), shared by all three versions.
- `*_impl.py`: only the quantum part, as a `measure_batch()` function. Identical rounds are grouped, so each framework runs at most 16 small circuits.
- The random *choices* use NumPy (classical). On real hardware, Alice and Bob could get them from a QRNG (L1-13).

## Framework differences
Eve's interception is a **mid-circuit measurement** with no classical control after it: Qiskit uses Aer's `SamplerV2`; PennyLane `qml.measure(0)`; Cirq `cirq.measure(q, key="eve")`.

## Buggy variant
`buggy/*_no_sifting.py`: keeps **every** round, including those with mismatched bases. Bob's bit is a coin flip there, so the error rate is ~25% **with no eavesdropper**: a false alarm that would make Alice and Bob reject every key. The quantum part is perfect; the classical bookkeeping is wrong.

## Exercise
Make Eve intercept only 20% of the qubits. What error rate do you expect? Check it.

## What I learned
- Share a secret key; eavesdroppers leave fingerprints.
- Bug to watch for: keeps every round, including those with mismatched bases. Bob's bit is a coin flip there, so the error rate is ~25% with no eavesdropper: a false alarm that would make Alice and Bob reject every key.

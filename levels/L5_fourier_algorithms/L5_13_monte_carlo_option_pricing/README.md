# L5-13 · Monte Carlo with amplitude estimation

| | |
|---|---|
| Level | L5 Fourier-based algorithms · 5.4 Amplitude estimation |
| Concept | Toy option pricing: expected payoff as an amplitude |
| Qubits | 4 (3 price + 1 objective) |
| Prerequisites | L5-12, L3-10 |
| Frameworks | Qiskit · PennyLane · Cirq |

## What it does
Prices a toy **European call option**: E[max(0, S − K)].

| | Value |
|---|---|
| Prices S (8 levels, q0 q1 q2) | 1.0, 1.5, …, 4.5 |
| Probabilities | weights 1, 4, 8, 10, 9, 6, 3, 1, normalised (÷ 42) |
| Strike K | 3.0 |
| Payoff | 0 for S ≤ 3, then 0.5, 1.0, 1.5 |
| Exact option value | 7.5/42 = 0.1786 |

| Step | What happens |
|---|---|
| 1. Load distribution | binary tree of controlled RYs: q0 q1 q2 → Σ √pᵢ \|i⟩ (as in L3-10) |
| 2. Payoff rotation | RY(2·arcsin√fᵢ) on q3 controlled on price = i, fᵢ = payoffᵢ / 1.5 |
| Result | a = P(q3 = 1) = E[payoff] / 1.5 = 0.1190 |
| 3. Estimate a | run Q^k·A for k = 0, 1, 2, 4 (200 shots each), fit θ_a by maximum likelihood |

Step 3 is **maximum-likelihood amplitude estimation** (Suzuki et al., 2020): no counting register, unlike L5-12. P_k = sin²((2k+1)θ_a). The "shots" are round(200·P_k), so every framework gets the same data.

## Expected output
```

     ┌────────────┐                                                                                                                      
q_0: ┤ Ry(1.4754) ├──────o──────────────■─────────────o─────────────o─────────────■────────────■───────────■────────────■───────────■────
     └────────────┘┌─────┴──────┐┌──────┴──────┐      │             │             │            │           │            │           │    
q_1: ──────────────┤ Ry(2.1715) ├┤ Ry(0.95336) ├──────o─────────────■─────────────o────────────■───────────o────────────■───────────■────
                   └────────────┘└─────────────┘┌─────┴──────┐┌─────┴──────┐┌─────┴──────┐┌────┴────┐      │            │           │    
q_2: ───────────────────────────────────────────┤ Ry(2.2143) ├┤ Ry(1.6821) ├┤ Ry(1.3694) ├┤ Ry(π/3) ├──────■────────────o───────────■────
                                                └────────────┘└────────────┘└────────────┘└─────────┘┌─────┴─────┐┌─────┴──────┐┌───┴───┐
q_3: ────────────────────────────────────────────────────────────────────────────────────────────────┤ Ry(1.231) ├┤ Ry(1.9106) ├┤ Ry(π) ├
                                                                                                     └───────────┘└────────────┘└───────┘
prices  : [1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5]  strike 3.0
P(price): [0.0238, 0.0952, 0.1905, 0.2381, 0.2143, 0.1429, 0.0714, 0.0238]
payoff  : [0.0, 0.0, 0.0, 0.0, 0.0, 0.5, 1.0, 1.5]
a = P(objective = 1): circuit 0.119048   classical 0.119048
k | P(objective = 1) after Q^k A | sin^2((2k+1) theta_a)
0 | 0.119048                     | 0.119048
1 | 0.758287                     | 0.758287
2 | 0.964120                     | 0.964120
4 | 0.000833                     | 0.000833
option value: exact 0.178571   amplitude estimation 0.176852   (200 shots per k)

```

## Run it
```
python levels/L5_fourier_algorithms/L5_13_monte_carlo_option_pricing/qiskit_impl.py
```

## Framework differences
| | Qiskit | PennyLane | Cirq |
|---|---|---|---|
| Rotation controlled on price = i | `RYGate(θ).control(3, ctrl_state=bits[::-1])` | `qml.ctrl(qml.RY(θ, 3), control=…, control_values=bits)` | `cirq.ry(θ).on(t).controlled_by(…, control_values=bits)` |
| Reflection about \|0000⟩ | X all · multi-controlled Z · X all | `qml.FlipSign([0, 0, 0, 0], …)` | X all · `cirq.Z(t).controlled_by(…)` · X all |
| Built-in | `qiskit_finance` exists (not used) | none used | none |

## Buggy variant
`buggy/*_price_bits_reversed.py`: the payoff rotation reads the price register in reverse bit order. Price i gets the payoff of rev(i): 3 (011) gets the payoff of 6 (110).

| Test | Catches the bug? |
|---|---|
| distribution loading alone | **no**: the loader is correct |
| uniform distribution: a and option value | **no**: averaging over all prices hides which price got which payoff |
| bell-shaped distribution: a | **yes**: 29/126 instead of 15/126 |
| option value estimate | **yes**: 0.345 instead of 0.179 |

**Testing lesson:** a uniform distribution is symmetric under any relabelling of prices, so it can't catch a bit-order bug. Test with a non-uniform distribution.

## Exercise
Change the strike to 2.5. Work out F_MAX and the exact option value by hand, then run it. Does the 200-shot estimate stay within 0.005?

## What I learned
- Toy option pricing: expected payoff as an amplitude.
- Bug to watch for: the payoff rotation reads the price register in reverse bit order.
- Testing: a uniform distribution is symmetric under any relabelling of prices, so it can't catch a bit-order bug. Test with a non-uniform distribution.

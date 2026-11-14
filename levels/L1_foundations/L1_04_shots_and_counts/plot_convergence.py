"""Plot how the estimate of P(1) gets closer to 0.5 as shots increase.

Run from the repo root:
    python levels/L1_foundations/L1_04_shots_and_counts/plot_convergence.py            (Qiskit)
    python levels/L1_foundations/L1_04_shots_and_counts/plot_convergence.py cirq       (or pennylane)
Saves shots_convergence.png next to this file.
"""
import importlib.util
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
FRAMEWORK = sys.argv[1] if len(sys.argv) > 1 else "qiskit"
SHOT_VALUES = [10, 30, 100, 300, 1000, 3000, 10_000]
TRIALS = 30  # repeat each experiment 30 times with different seeds

spec = importlib.util.spec_from_file_location("impl", HERE / f"{FRAMEWORK}_impl.py")
impl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(impl)

BLUE, BAND, INK, MUTED = "#2a78d6", "#cde2fb", "#0b0b0b", "#52514e"
fig, ax = plt.subplots(figsize=(8, 4.5), facecolor="#fcfcfb")
ax.set_facecolor("#fcfcfb")

# Expected spread: standard error = 0.5 / sqrt(shots). 95% of runs land within +/- 2 of these.
x = np.logspace(1, 4, 200)
se = 0.5 / np.sqrt(x)
ax.fill_between(x, 0.5 - 2 * se, 0.5 + 2 * se, color=BAND, linewidth=0, zorder=1)
ax.axhline(0.5, color=MUTED, linewidth=1, linestyle="--", zorder=2)

for shots in SHOT_VALUES:
    estimates = [impl.estimate_p1(shots, seed=s) for s in range(TRIALS)]
    ax.scatter([shots] * TRIALS, estimates, s=28, color=BLUE, alpha=0.55,
               edgecolors="#fcfcfb", linewidths=0.8, zorder=3)

ax.set_xscale("log")
ax.set_xticks(SHOT_VALUES, [f"{s:,}" for s in SHOT_VALUES])
ax.set_ylim(0, 1)
ax.set_xlabel("Shots per experiment", color=MUTED)
ax.set_ylabel("Estimated P(1)", color=MUTED)
ax.set_title(f"More shots, closer to the true 0.5  ({FRAMEWORK}, {TRIALS} experiments per point)",
             color=INK, loc="left", fontsize=11)
ax.text(12, 0.5 + 2 * 0.5 / np.sqrt(12) + 0.02, "95% expected range", color=MUTED, fontsize=9)
ax.text(10_500, 0.51, "true value 0.5", color=MUTED, fontsize=9, ha="right", va="bottom")
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
for side in ("left", "bottom"):
    ax.spines[side].set_color("#d6d5d0")
ax.tick_params(colors=MUTED)
ax.grid(axis="y", color="#ecebe8", linewidth=0.8)
ax.set_axisbelow(True)

fig.tight_layout()
out = HERE / "shots_convergence.png"
fig.savefig(out, dpi=150)
print(f"Saved {out}")

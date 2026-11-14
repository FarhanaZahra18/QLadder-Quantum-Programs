"""Plot the interference curve P(1) = sin^2(phi/2), with sampled points on top.

Run from the repo root:
    python levels/L1_foundations/L1_09_interference/plot_interference.py         (Qiskit)
    python levels/L1_foundations/L1_09_interference/plot_interference.py cirq    (or pennylane)
Saves interference.png next to this file.
"""
import importlib.util
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
FRAMEWORK = sys.argv[1] if len(sys.argv) > 1 else "qiskit"
SHOTS = 200

spec = importlib.util.spec_from_file_location("impl", HERE / f"{FRAMEWORK}_impl.py")
impl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(impl)

BLUE, INK, MUTED, SURF = "#2a78d6", "#0b0b0b", "#52514e", "#fcfcfb"
fig, ax = plt.subplots(figsize=(8, 4.5), facecolor=SURF)
ax.set_facecolor(SURF)

phi_line = np.linspace(0, 2 * np.pi, 300)
ax.plot(phi_line, np.sin(phi_line / 2) ** 2, color=MUTED, linewidth=2, zorder=2)

phi_pts = np.linspace(0, 2 * np.pi, 25)
p_sampled = [impl.sample(p, shots=SHOTS, seed=i).get("1", 0) / SHOTS for i, p in enumerate(phi_pts)]
ax.scatter(phi_pts, p_sampled, s=40, color=BLUE, edgecolors=SURF, linewidths=1.5, zorder=3)

ax.set_xticks([0, np.pi / 2, np.pi, 3 * np.pi / 2, 2 * np.pi], ["0", "π/2", "π", "3π/2", "2π"])
ax.set_ylim(-0.03, 1.03)
ax.set_xlabel("Phase φ between the two H gates", color=MUTED)
ax.set_ylabel("P(1)", color=MUTED)
ax.set_title(f"Interference: the phase decides the outcome  ({FRAMEWORK}, {SHOTS} shots per dot)",
             color=INK, loc="left", fontsize=11)
ax.text(0.12, 0.6, "line: theory, sin²(φ/2)", color=MUTED, fontsize=9)
ax.text(0.12, 0.53, "dots: measured", color=BLUE, fontsize=9)
arrow = dict(arrowstyle="->", color=MUTED, linewidth=0.8)
ax.annotate("φ = 0: paths cancel on |1⟩", xy=(0.05, 0.01), xytext=(1.9, 0.1), color=MUTED, fontsize=9, arrowprops=arrow)
ax.annotate("φ = π: paths cancel on |0⟩", xy=(np.pi + 0.05, 0.99), xytext=(4.35, 0.9), color=MUTED, fontsize=9, arrowprops=arrow)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
for side in ("left", "bottom"):
    ax.spines[side].set_color("#d6d5d0")
ax.tick_params(colors=MUTED)
ax.grid(axis="y", color="#ecebe8", linewidth=0.8)
ax.set_axisbelow(True)
fig.tight_layout()
out = HERE / "interference.png"
fig.savefig(out, dpi=150)
print(f"Saved {out}")

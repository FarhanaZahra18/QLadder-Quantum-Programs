"""Plot the CHSH value S against the angle theta (a = 0, b = theta, a' = 2 theta, b' = 3 theta).

Run from the repo root:
    python levels/L2_multi_qubit_entanglement/L2_18_chsh_inequality/plot_chsh.py          (Qiskit)
    python levels/L2_multi_qubit_entanglement/L2_18_chsh_inequality/plot_chsh.py cirq     (or pennylane)
Saves chsh.png next to this file.
"""
import importlib.util
import sys
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

HERE = Path(__file__).parent
FRAMEWORK = sys.argv[1] if len(sys.argv) > 1 else "qiskit"
spec = importlib.util.spec_from_file_location("impl", HERE / f"{FRAMEWORK}_impl.py")
impl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(impl)
common = impl.common

BLUE, INK, MUTED, SURF, BAND = "#2a78d6", "#0b0b0b", "#52514e", "#fcfcfb", "#ecebe8"
fig, ax = plt.subplots(figsize=(8, 4.5), facecolor=SURF)
ax.set_facecolor(SURF)

ax.axhspan(-2, 2, color=BAND, zorder=0)
ax.axhline(2, color=MUTED, linewidth=1, linestyle="--")
ax.axhline(2 * np.sqrt(2), color=MUTED, linewidth=1, linestyle=":")

theta = np.linspace(0, np.pi, 200)
ax.plot(theta, 3 * np.cos(theta) - np.cos(3 * theta), color=MUTED, linewidth=1.5, zorder=2)
pts = np.linspace(0, np.pi, 17)
ax.scatter(pts, [impl.S(common.angles_for(t)) for t in pts], s=40, color=BLUE, edgecolors=SURF, linewidths=1.5, zorder=3)

ax.text(np.pi - 0.05, 2.08, "classical limit |S| ≤ 2", color=MUTED, fontsize=9, ha="right")
ax.text(np.pi - 0.05, 2 * np.sqrt(2) + 0.08, "quantum max 2√2 ≈ 2.83", color=MUTED, fontsize=9, ha="right")
ax.annotate("best angle θ = π/4", xy=(np.pi / 4, 2 * np.sqrt(2)), xytext=(1.3, 2.55), color=BLUE, fontsize=9,
            arrowprops=dict(arrowstyle="->", color=BLUE, linewidth=0.8))
ax.text(0.05, -1.85, "inside the band: explainable classically", color=MUTED, fontsize=9)
ax.set_xticks([0, np.pi / 4, np.pi / 2, 3 * np.pi / 4, np.pi], ["0", "π/4", "π/2", "3π/4", "π"])
ax.set_ylim(-3.1, 3.3)
ax.set_xlabel("Angle θ   (a = 0, b = θ, a′ = 2θ, b′ = 3θ)", color=MUTED)
ax.set_ylabel("CHSH value S", color=MUTED)
ax.set_title(f"Entanglement beats every classical strategy  ({FRAMEWORK}, exact)", color=INK, loc="left", fontsize=11)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
for side in ("left", "bottom"):
    ax.spines[side].set_color("#d6d5d0")
ax.tick_params(colors=MUTED)
fig.tight_layout()
out = HERE / "chsh.png"
fig.savefig(out, dpi=150)
print(f"Saved {out}")

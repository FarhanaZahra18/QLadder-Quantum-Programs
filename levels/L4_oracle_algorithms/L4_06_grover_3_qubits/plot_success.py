"""L4-06 plot: Grover success probability vs number of iterations (N = 8, M = 1, 2, 3).
Run from the repo root:  python levels/L4_oracle_algorithms/L4_06_grover_3_qubits/plot_success.py
Writes success_vs_iterations.png next to this file. Values come from qiskit_impl.py."""
import importlib.util
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).parent
_spec = importlib.util.spec_from_file_location("l4_06_qiskit", HERE / "qiskit_impl.py")
q = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(q)

SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
SERIES = [(["101"], "#2a78d6", "o"), (["011", "110"], "#eb6834", "s"), (["001", "010", "111"], "#1baf7a", "^")]
KS = list(range(9))

fig, ax = plt.subplots(figsize=(7.5, 4.6), facecolor=SURFACE)
ax.set_facecolor(SURFACE)
for marked, color, marker in SERIES:
    m = len(marked)
    ps = [q.p_success(marked, k) for k in KS]
    best = q.optimal_iterations(3, m)
    ax.plot(KS, ps, color=color, lw=2, marker=marker, ms=8, markeredgecolor=SURFACE, markeredgewidth=2,
            label=f"M = {m} marked", zorder=3)
    ax.plot([best], [ps[best]], marker="o", ms=16, mfc="none", mec=INK2, mew=1.2, zorder=4)
    ax.annotate(f"M = {m}", (KS[-1], ps[-1]), xytext=(8, 0), textcoords="offset points",
                va="center", color=INK, fontsize=9)
ax.set_xticks(KS)
ax.set_ylim(0, 1.05)
ax.set_xlim(-0.3, KS[-1] + 0.9)
ax.set_xlabel("Grover iterations k", color=INK2)
ax.set_ylabel("P(success)", color=INK2)
ax.set_title("Grover on 3 qubits (N = 8): success rises, peaks, then falls\n"
             "ringed points = first peak, k = floor(π / 4θ)", color=INK, fontsize=10, loc="left")
ax.grid(axis="y", color=GRID, lw=0.8)
for side in ("top", "right"):
    ax.spines[side].set_visible(False)
for side in ("left", "bottom"):
    ax.spines[side].set_color(GRID)
ax.tick_params(colors=INK2)
ax.legend(frameon=False, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=3, fontsize=9, labelcolor=INK)
fig.tight_layout()
out = HERE / "success_vs_iterations.png"
fig.savefig(out, dpi=150, facecolor=SURFACE)
print("wrote", out)

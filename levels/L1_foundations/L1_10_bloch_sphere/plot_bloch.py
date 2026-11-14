"""Draw the six cardinal states and one tilted state on the Bloch sphere.

Run from the repo root:
    python levels/L1_foundations/L1_10_bloch_sphere/plot_bloch.py          (Qiskit)
    python levels/L1_foundations/L1_10_bloch_sphere/plot_bloch.py cirq     (or pennylane)
Saves bloch_sphere.png next to this file.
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

BLUE, ORANGE, INK, MUTED, SURF = "#2a78d6", "#eb6834", "#0b0b0b", "#52514e", "#fcfcfb"
fig = plt.figure(figsize=(6.5, 6.5), facecolor=SURF)
ax = fig.add_subplot(projection="3d", facecolor=SURF)

u, v = np.mgrid[0:2 * np.pi:60j, 0:np.pi:30j]
ax.plot_wireframe(np.cos(u) * np.sin(v), np.sin(u) * np.sin(v), np.cos(v), color="#d6d5d0", linewidth=0.4)
for axis in np.eye(3):
    ax.plot(*np.stack([-axis, axis]).T, color=MUTED, linewidth=0.8)

labels = {"0": "|0⟩", "1": "|1⟩", "+": "|+⟩", "-": "|−⟩", "+i": "|+i⟩", "-i": "|−i⟩"}
for s, lab in labels.items():
    x, y, z = impl.bloch_vector(s)
    ax.scatter(x, y, z, s=60, color=BLUE, depthshade=False)
    ax.text(x * 1.28, y * 1.28, z * 1.2, lab, color=INK, fontsize=11, ha="center", va="center")

t = impl.bloch_vector_angles(np.pi / 3, 3 * np.pi / 4)
ax.quiver(0, 0, 0, *t, color=ORANGE, linewidth=2, arrow_length_ratio=0.12)
ax.text(t[0], t[1], t[2], "θ = π/3, φ = 3π/4  ", color=ORANGE, fontsize=10, ha="right", va="center")

ax.set_box_aspect((1, 1, 1))
ax.set_axis_off()
ax.view_init(elev=18, azim=-60)
ax.set_title(f"Bloch sphere: six cardinal states + one tilted state ({FRAMEWORK})", color=INK, fontsize=11)
fig.tight_layout()
out = HERE / "bloch_sphere.png"
fig.savefig(out, dpi=150)
print(f"Saved {out}")

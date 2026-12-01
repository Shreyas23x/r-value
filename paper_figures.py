"""Figures 2 and 3 for the full paper.

Fig 2: spectral structure of the pillar correlation matrix (heatmap + scree).
Fig 3: cost-exponent sensitivity -- how alpha trades production signal
       against salary neutrality.
"""
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import LinearSegmentedColormap

SURF, INK, INK2, MUTED = "#fcfcfb", "#0b0b0b", "#52514e", "#9a988f"
BLUE, ORANGE, GRID = "#2a78d6", "#eb6834", "#e8e6e0"
LAB = ["box", "eff", "off", "def", "PIE"]

A = json.load(open("output/paper_analysis.json"))

# ---------------------------------------------------------------- Figure 2
C = np.array(A["spectral"]["corr"])
lam = np.array(A["spectral"]["eigenvalues"])
expl = np.array(A["spectral"]["explained"])

fig, (ax1, ax2) = plt.subplots(
    1, 2, figsize=(11.2, 4.5), facecolor=SURF,
    gridspec_kw={"width_ratios": [1.05, 1.0], "wspace": 0.30})

cmap = LinearSegmentedColormap.from_list("seq", ["#ffffff", "#9dc3ee", BLUE])
ax1.set_facecolor(SURF)
im = ax1.imshow(C, cmap=cmap, vmin=0, vmax=1)
for i in range(5):
    for j in range(5):
        ax1.text(j, i, f"{C[i, j]:.2f}", ha="center", va="center", fontsize=9.5,
                 color="white" if C[i, j] > 0.62 else INK)
ax1.set_xticks(range(5), LAB, fontsize=10, color=INK2)
ax1.set_yticks(range(5), LAB, fontsize=10, color=INK2)
ax1.tick_params(length=0)
for s in ax1.spines.values():
    s.set_visible(False)
ax1.set_title("(a)  Pillar correlation matrix", fontsize=11, color=INK,
              loc="left", pad=10)
cb = fig.colorbar(im, ax=ax1, fraction=0.045, pad=0.03)
cb.outline.set_visible(False)
cb.ax.tick_params(colors=INK2, labelsize=8.5, length=3)

ax2.set_facecolor(SURF)
x = np.arange(1, 6)
ax2.bar(x, expl * 100, color=BLUE, edgecolor=SURF, linewidth=1.0, width=0.62,
        zorder=3)
for xi, e in zip(x, expl * 100):
    ax2.annotate(f"{e:.1f}%", (xi, e), xytext=(0, 4), textcoords="offset points",
                 ha="center", fontsize=8.8, color=INK2)
ax2.plot(x, np.cumsum(expl) * 100, color=ORANGE, lw=2.0, marker="o", ms=5,
         zorder=4, label="cumulative")
ax2.axhline(100 / 5, color=INK, lw=1.0, ls=(0, (4, 3)), alpha=0.5, zorder=2)
ax2.annotate("equal-variance baseline (20%)", xy=(5.42, 20), xytext=(0, 5),
             textcoords="offset points", fontsize=8.2, color=MUTED, ha="right")
ax2.set_xticks(x, [f"PC{i}" for i in x], fontsize=10, color=INK2)
ax2.set_ylabel("variance explained (%)", fontsize=9.6, color=INK2)
ax2.set_ylim(0, 108)
ax2.tick_params(colors=INK2, labelsize=9, length=3, width=0.8)
for s in ("top", "right", "left"):
    ax2.spines[s].set_visible(False)
ax2.spines["bottom"].set_color("#d8d6d0")
ax2.grid(axis="y", color=GRID, lw=0.7)
ax2.set_axisbelow(True)
leg = ax2.legend(frameon=False, fontsize=9, loc="center right")
for t in leg.get_texts():
    t.set_color(INK2)
ax2.set_title("(b)  Eigenvalue spectrum", fontsize=11, color=INK, loc="left",
              pad=10)

fig.subplots_adjust(left=0.085, right=0.975, top=0.88, bottom=0.11)
fig.savefig("output/figure2_spectral.png", dpi=300, facecolor=SURF)
print("saved output/figure2_spectral.png")

# ---------------------------------------------------------------- Figure 3
rows = A["cost_exponent"]
al = np.array([r["alpha"] for r in rows])
rw = np.array([r["rho_with_WPS"] for r in rows])
rs = np.array([r["rho_with_salary"] for r in rows])

fig, ax = plt.subplots(figsize=(8.4, 4.6), facecolor=SURF)
ax.set_facecolor(SURF)
ax.axhline(0, color=INK, lw=1.0, alpha=0.45, zorder=2)
ax.plot(al, rw, color=BLUE, lw=2.2, marker="o", ms=6, zorder=4,
        label=r"$\rho$(R-Value, WPS)   production signal retained")
ax.plot(al, rs, color=ORANGE, lw=2.2, marker="o", ms=6, zorder=4,
        label=r"$\rho$(R-Value, salary)   residual salary dependence")

ax.axvspan(0.25, 0.35, color=BLUE, alpha=0.07, zorder=1)
ax.axvline(0.35, color=INK, lw=1.2, ls=(0, (4, 3)), alpha=0.7, zorder=3)
ax.annotate("operating point\n$\\alpha = 0.35$", xy=(0.35, -0.95),
            xytext=(6, 0), textcoords="offset points", fontsize=9, color=INK)
ax.annotate("salary-neutral\nnear $\\alpha\\approx0.25$", xy=(0.25, 0.02),
            xytext=(-8, 26), textcoords="offset points", fontsize=8.6,
            color=MUTED, ha="right")

ax.set_xlabel(r"cost exponent  $\alpha$  in  $(\overline{CI}/CI_i)^{\alpha}$",
              fontsize=10, color=INK2, labelpad=8)
ax.set_ylabel("Spearman correlation", fontsize=10, color=INK2, labelpad=8)
ax.set_xlim(-0.03, 1.03)
ax.set_ylim(-1.05, 1.08)
ax.tick_params(colors=INK2, labelsize=9, length=3, width=0.8)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.spines["bottom"].set_color("#d8d6d0")
ax.grid(axis="y", color=GRID, lw=0.7)
ax.set_axisbelow(True)
leg = ax.legend(frameon=False, fontsize=9, loc="upper center",
                bbox_to_anchor=(0.5, 1.17), ncol=1, handletextpad=0.6)
for t in leg.get_texts():
    t.set_color(INK2)
fig.subplots_adjust(left=0.10, right=0.975, top=0.80, bottom=0.17)
fig.savefig("output/figure3_cost_exponent.png", dpi=300, facecolor=SURF)
print("saved output/figure3_cost_exponent.png")

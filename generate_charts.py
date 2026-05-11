"""
generate_charts.py
------------------
Generates two supporting charts for the Workforce Qualification Analytics
portfolio README:

  1. score_distribution.png  — composite qualification score distribution
  2. audit_outcomes.png     — stacked bar of audit classifications by month

SYNTHETIC DATA ONLY.
"""

import pathlib
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker

ASSETS = pathlib.Path(__file__).parent / "assets"
ASSETS.mkdir(exist_ok=True)

# ── Shared palette ────────────────────────────────────────────────────────────

BG      = "#0F141E"
SURFACE = "#161D2C"
BORDER  = "#2D3A52"
MUTED   = "#78899A"
DIM     = "#465872"

COLORS = {
    "needs":   "#EB5050",
    "below":   "#F57841",
    "normal":  "#5294E2",
    "above":   "#F5B041",
    "exceeds": "#34C77E",
}

# ── 1. Score distribution ───────────────────────────────────────────────────────

tiers  = ["Needs\nImprovement", "Below\nNormal", "Normal", "Above\nNormal", "Exceeds"]
counts = [18, 22, 96, 28, 11]
colors = [COLORS["needs"], COLORS["below"], COLORS["normal"], COLORS["above"], COLORS["exceeds"]]
pctile = ["0–10th", "10–20th", "20–80th", "80–90th", "90–100th"]

fig, ax = plt.subplots(figsize=(9, 4.8), facecolor=BG)
ax.set_facecolor(SURFACE)

x = np.arange(len(tiers))
bars = ax.bar(x, counts, color=colors, width=0.52, zorder=3, linewidth=0)

# Value labels above bars
for bar, count in zip(bars, counts):
    ax.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 1.5,
        str(count),
        ha="center", va="bottom",
        fontsize=11, fontweight="bold",
        color=bar.get_facecolor(),
    )

# Percentile sub-labels below x-axis ticks
ax.set_xticks(x)
ax.set_xticklabels(tiers, fontsize=10, color=MUTED)
for i, (xi, pct) in enumerate(zip(x, pctile)):
    ax.text(xi, -14, pct, ha="center", va="top", fontsize=8, color=DIM)

# Gridlines
ax.yaxis.set_major_locator(mticker.MultipleLocator(20))
ax.yaxis.set_minor_locator(mticker.MultipleLocator(10))
ax.grid(axis="y", color=BORDER, lw=0.6, zorder=0)
ax.set_axisbelow(True)

# Spines
for spine in ax.spines.values():
    spine.set_visible(False)
ax.tick_params(axis="both", colors=MUTED, length=0)
ax.yaxis.set_tick_params(labelcolor=DIM, labelsize=9)

ax.set_ylim(0, 105)
ax.set_ylabel("Employees", color=MUTED, fontsize=9, labelpad=8)

ax.set_title(
    "Composite Score Distribution",
    fontsize=14, fontweight="bold", color="#DCE4F0", pad=14,
)
ax.text(
    0.5, 1.01,
    "Weighted percentile rank across all training and performance dimensions  ·  n = 175 employees",
    ha="center", va="bottom", transform=ax.transAxes,
    fontsize=8.5, color=MUTED,
)

fig.text(
    0.5, 0.01,
    "SYNTHETIC DATA — generated for portfolio illustration only.",
    ha="center", va="bottom", fontsize=7.5, color=DIM, style="italic",
)

plt.tight_layout(rect=[0, 0.04, 1, 1])
OUT1 = ASSETS / "score_distribution.png"
plt.savefig(OUT1, dpi=180, bbox_inches="tight", facecolor=BG, edgecolor="none")
print(f"Saved -> {OUT1}")
plt.close()

# ── 2. Audit outcomes stacked bar ─────────────────────────────────────────────

months = ["Jan", "Feb", "Mar", "Apr", "May"]
data = {
    "Continue":        [9,  7, 10,  8, 11],
    "Coach & Continue":[3,  4,  3,  5,  4],
    "Retrain Required":[2,  3,  2,  3,  2],
    "Stop & Escalate": [1,  1,  1,  2,  1],
}
cls_colors = {
    "Continue":         COLORS["exceeds"],
    "Coach & Continue": COLORS["above"],
    "Retrain Required": COLORS["below"],
    "Stop & Escalate":  COLORS["needs"],
}

fig, ax = plt.subplots(figsize=(9, 4.8), facecolor=BG)
ax.set_facecolor(SURFACE)

x      = np.arange(len(months))
bottom = np.zeros(len(months))

for cls_name, cls_vals in data.items():
    vals = np.array(cls_vals)
    bars = ax.bar(
        x, vals, bottom=bottom,
        color=cls_colors[cls_name],
        label=cls_name,
        width=0.48,
        zorder=3,
        linewidth=0,
        alpha=0.88,
    )
    # Segment labels (skip if too thin)
    for xi, val, bot in zip(x, vals, bottom):
        if val >= 2:
            ax.text(
                xi, bot + val / 2,
                str(val),
                ha="center", va="center",
                fontsize=8.5, fontweight="bold",
                color="white", alpha=0.85,
            )
    bottom += vals

# Totals above stacks
for xi, tot in enumerate(bottom):
    ax.text(
        xi, tot + 0.5, str(int(tot)),
        ha="center", va="bottom",
        fontsize=10, fontweight="bold", color=MUTED,
    )

ax.set_xticks(x)
ax.set_xticklabels(months, fontsize=11, color=MUTED)
ax.yaxis.set_major_locator(mticker.MultipleLocator(5))
ax.grid(axis="y", color=BORDER, lw=0.6, zorder=0)
ax.set_axisbelow(True)

for spine in ax.spines.values():
    spine.set_visible(False)
ax.tick_params(axis="both", colors=MUTED, length=0)
ax.yaxis.set_tick_params(labelcolor=DIM, labelsize=9)
ax.set_ylim(0, 25)
ax.set_ylabel("Audit Count", color=MUTED, fontsize=9, labelpad=8)

ax.legend(
    loc="upper left",
    frameon=False,
    labelcolor=[cls_colors[c] for c in data],
    fontsize=9,
    ncol=4,
)

ax.set_title(
    "Audit Outcomes by Month",
    fontsize=14, fontweight="bold", color="#DCE4F0", pad=14,
)
ax.text(
    0.5, 1.01,
    "Classification captured via structured in-app audit intake form",
    ha="center", va="bottom", transform=ax.transAxes,
    fontsize=8.5, color=MUTED,
)

fig.text(
    0.5, 0.01,
    "SYNTHETIC DATA — generated for portfolio illustration only.",
    ha="center", va="bottom", fontsize=7.5, color=DIM, style="italic",
)

plt.tight_layout(rect=[0, 0.04, 1, 1])
OUT2 = ASSETS / "audit_outcomes.png"
plt.savefig(OUT2, dpi=180, bbox_inches="tight", facecolor=BG, edgecolor="none")
print(f"Saved -> {OUT2}")
plt.close()
"""
spider_chart.py
---------------
Generates a radar / spider chart for the Workforce Qualification Analytics
portfolio README.

8 axes across 3 conceptual groupings — each group gets its own color applied
to axis spokes, tick labels, and the shaded fill ring segment on the outer edge.

All values are percentile ranks (0–100), normalized within department + shift,
so higher is always better (Human Error is inverted before plotting:
score = 100 – raw_error_percentile).

SYNTHETIC DATA ONLY. No real employee records are used.
"""

import pathlib
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.path import Path
from matplotlib.patches import PathPatch
from matplotlib.colors import to_rgba

ASSETS = pathlib.Path(__file__).parent / "assets"
ASSETS.mkdir(exist_ok=True)

# ── Axes & groupings ──────────────────────────────────────────────────────────

AXES = [
    "% On-Time\nTraining",
    "Training\nRank",
    "Practice\nRate",
    "Qualification\nRank",
    "Qualification\nDepth",
    "Qualification\nRecency",
    "Human\nError",
    "Quality\nConversations",
    "Attendance",
    "Tenure",
]

N = len(AXES)

GROUPS = {
    "Training":      {"indices": [0, 1],    "color": "#5294E2"},   # blue
    "Productivity":  {"indices": [2],       "color": "#A87FE0"},   # violet
    "Qualification": {"indices": [3, 4, 5], "color": "#34C77E"},   # green
    "Performance":   {"indices": [6, 7],    "color": "#F5B041"},   # amber
    "Continuity":   {"indices": [8, 9],    "color": "#4DC9C9"},   # teal
}

# Map each axis index → its group color
AXIS_COLORS = {}
for grp_name, grp in GROUPS.items():
    for i in grp["indices"]:
        AXIS_COLORS[i] = grp["color"]

# ── Synthetic data ────────────────────────────────────────────────────────────
# Percentile ranks 0–100 (higher = better on every axis)

PROFILES = {
    "Employee E-2847":   [72, 68, 36, 31, 44, 28, 63, 71, 88, 45],
    "Department Avg":    [61, 58, 53, 52, 55, 50, 55, 60, 75, 55],
    "Global Avg":        [55, 55, 55, 55, 55, 55, 55, 55, 70, 55],
}

PROFILE_STYLES = {
    "Employee E-2847": {"color": "#DCE4F0", "alpha": 0.18, "lw": 2.2,  "ls": "-",  "zorder": 5},
    "Department Avg":  {"color": "#5294E2", "alpha": 0.10, "lw": 1.6,  "ls": "--", "zorder": 4},
    "Global Avg":      {"color": "#465872", "alpha": 0.06, "lw": 1.2,  "ls": ":",  "zorder": 3},
}

# ── Helpers ───────────────────────────────────────────────────────────────────

def radar_angles(n):
    """Return n evenly-spaced angles starting from top (π/2), going clockwise."""
    angles = np.linspace(np.pi / 2, np.pi / 2 + 2 * np.pi, n, endpoint=False)
    return angles[::-1]          # clockwise


def close_path(values, angles):
    """Close the polygon by appending the first point."""
    return np.concatenate([values, [values[0]]]), np.concatenate([angles, [angles[0]]])

# ── Figure setup ─────────────────────────────────────────────────────────────

BG       = "#0F141E"
SURFACE  = "#161D2C"
BORDER   = "#2D3A52"
MUTED    = "#78899A"
DIM      = "#465872"

fig = plt.figure(figsize=(9, 10), facecolor=BG)
# Explicit position leaves a clean top strip (0.78–1.0) for title + legends + subtitle
ax = fig.add_axes((0.10, 0.05, 0.80, 0.72), polar=True, facecolor=SURFACE)

fig.patch.set_facecolor(BG)

angles = radar_angles(N)

# ── Concentric grid rings ────────────────────────────────────────────────────

ring_values = [20, 40, 60, 80, 100]
for rv in ring_values:
    r = rv / 100
    ring_angles = np.linspace(0, 2 * np.pi, 360)
    ax.plot(ring_angles, [r] * 360, color=BORDER, lw=0.5, zorder=1)
    ax.text(
        np.pi / 2, r + 0.02, f"{rv}",
        ha="center", va="bottom",
        fontsize=7.5, color=DIM,
        fontfamily="DejaVu Sans",
    )

# ── Colored axis spokes ──────────────────────────────────────────────────────

for i, (angle, label) in enumerate(zip(angles, AXES)):
    color = AXIS_COLORS[i]

    # Spoke line
    ax.plot(
        [angle, angle], [0, 1.0],
        color=color, lw=1.4, alpha=0.55, zorder=2,
    )

    # Outer tick mark
    ax.plot(angle, 1.0, "o", color=color, ms=4, zorder=6)

    # Axis label
    label_r = 1.26
    ha = "center"
    va = "center"
    # Fine-tune label position based on octant
    deg = np.degrees(angle) % 360
    if deg < 22.5 or deg >= 337.5:    # right
        ha = "left";   va = "center"
    elif deg < 67.5:                   # upper-right
        ha = "left";   va = "bottom"
    elif deg < 112.5:                  # top
        ha = "center"; va = "bottom"
    elif deg < 157.5:                  # upper-left
        ha = "right";  va = "bottom"
    elif deg < 202.5:                  # left
        ha = "right";  va = "center"
    elif deg < 247.5:                  # lower-left
        ha = "right";  va = "top"
    elif deg < 292.5:                  # bottom
        ha = "center"; va = "top"
    else:                              # lower-right
        ha = "left";   va = "top"

    ax.text(
        angle, label_r, label,
        ha=ha, va=va,
        fontsize=9, color=color,
        fontfamily="DejaVu Sans",
        fontweight="semibold",
        multialignment="center",
    )

# ── Colored arc segments on outer ring (group identity band) ─────────────────

for grp_name, grp in GROUPS.items():
    idx   = grp["indices"]
    color = grp["color"]

    # Arc spanning to midpoint between adjacent group axes (seamless ring)
    half_gap = np.pi / N * 0.5
    arc_start = angles[idx[0]]  + half_gap
    arc_end   = angles[idx[-1]] - half_gap
    arc_pts = np.linspace(arc_end, arc_start, 120)

    inner_r = 1.0
    outer_r = 1.12

    ax.fill_between(
        arc_pts,
        inner_r,
        outer_r,
        color=color,
        alpha=0.70,
        zorder=4,
        linewidth=0,
    )

# ── Profile polygons ─────────────────────────────────────────────────────────

for name, values in PROFILES.items():
    style = PROFILE_STYLES[name]
    norm  = [v / 100 for v in values]
    cv, ca = close_path(np.array(norm), angles)

    # Fill
    ax.fill(ca, cv, color=style["color"], alpha=style["alpha"], zorder=style["zorder"])

    # Border line
    ax.plot(
        ca, cv,
        color=style["color"],
        lw=style["lw"],
        ls=style["ls"],
        alpha=0.85,
        zorder=style["zorder"] + 1,
    )

    # Dot on each vertex (only for the individual employee)
    if name == "Employee E-2847":
        for ang, val in zip(angles, norm):
            ax.plot(ang, val, "o", color=style["color"], ms=5, zorder=10)

# ── Axis spine cleanup ────────────────────────────────────────────────────────

ax.set_yticks([])
ax.set_xticks([])
ax.spines["polar"].set_visible(False)
ax.set_ylim(0, 1.3)

# ── Group legend (top left) ──────────────────────────────────────────────────

group_handles = [
    mpatches.Patch(color=grp["color"], label=name, alpha=0.75)
    for name, grp in GROUPS.items()
]

profile_handles = [
    plt.Line2D(
        [0], [0],
        color=PROFILE_STYLES[name]["color"],
        lw=PROFILE_STYLES[name]["lw"],
        ls=PROFILE_STYLES[name]["ls"],
        alpha=0.85,
        label=name,
    )
    for name in PROFILES
]

legend_groups = ax.legend(
    handles=group_handles,
    loc="upper left",
    bbox_to_anchor=(0.06, 0.94),
    bbox_transform=fig.transFigure,
    frameon=False,
    labelcolor=[grp["color"] for grp in GROUPS.values()],
    fontsize=9,
    title="Axis Groups",
    title_fontsize=8,
)
legend_groups.get_title().set_color(MUTED)

legend_profiles = ax.legend(
    handles=profile_handles,
    loc="upper right",
    bbox_to_anchor=(0.98, 0.94),
    bbox_transform=fig.transFigure,
    frameon=False,
    labelcolor=[PROFILE_STYLES[n]["color"] for n in PROFILES],
    fontsize=9,
    title="Profiles",
    title_fontsize=8,
)
legend_profiles.get_title().set_color(MUTED)
ax.add_artist(legend_groups)

# ── Title & footnote ─────────────────────────────────────────────────────────

fig.text(
    0.5, 0.985,
    "Employee Profile",
    ha="center", va="top",
    fontsize=15, fontweight="bold", color="#DCE4F0",
    fontfamily="DejaVu Sans",
)
# Subtitle sits below the legends, just above the polar chart
fig.text(
    0.5, 0.855,
    "Percentile ranks normalized within department × shift  ·  Higher = better on all axes",
    ha="center", va="top",
    fontsize=9, color=MUTED,
    fontfamily="DejaVu Sans",
)
fig.text(
    0.5, 0.02,
    "SYNTHETIC DATA — generated for portfolio illustration only. No real employee records used.",
    ha="center", va="bottom",
    fontsize=7.5, color=DIM,
    fontfamily="DejaVu Sans",
    style="italic",
)

# ── Save ─────────────────────────────────────────────────────────────────────

OUT = ASSETS / "spider_chart.png"
plt.savefig(
    OUT,
    dpi=180,
    bbox_inches="tight",
    facecolor=BG,
    edgecolor="none",
)
print(f"Saved -> {OUT}")
plt.close()

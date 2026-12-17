"""Redraws Figures/iclflow.pdf (Fig. 9): the lifetime of translation units
through the alternating general/reasoning phases of Algorithm 2.

Values are percentages of all translation units. Layout, colors, and fonts
follow the original figure. Run: python Figures/iclflow.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.path import Path as MPath

matplotlib.rcParams["pdf.fonttype"] = 42  # embed TrueType, no Type 3 fonts
matplotlib.rcParams["ps.fonttype"] = 42

COLORS = {
    "start": "#bab0ac",
    "base_ok": "#4c78a8",
    "base_fail": "#f28e2b",
    "reason_ok": "#59a14f",
    "reason_fail": "#e15759",
}
LEGEND = [
    ("base_ok", "Base Success"),
    ("base_fail", "Base Failure"),
    ("reason_ok", "Reason Success"),
    ("reason_fail", "Reason Failure"),
]

# Geometry in points, matching the original figure.
FIG_W, FIG_H = 428.744, 219.119
AX_X0, AX_Y0, AX_W, AX_H = 27.2, 41.419, 374.4, 159.9
PT_PER_PCT = 1.159  # node height per percent of translation units
MIN_H = 1.4  # minimum node height
NODE_W_PT = 9.6
CURVE = 0.42  # Bezier control-point offset, as a fraction of the gap

# name: (transition index, kind, percent, node bottom in pt above the x-axis)
NODES = {
    "n0": (0, "start", 100.00, 37.00),
    "n1_ok": (1, "base_ok", 86.41, 52.75),
    "n1_fail": (1, "base_fail", 13.59, 30.95),
    "n2_fail": (2, "reason_fail", 9.06, 61.20),
    "n2_ok": (2, "reason_ok", 4.53, 4.65),
    "n3_fail": (3, "base_fail", 3.02, 71.20),
    "n3_ok": (3, "base_ok", 6.04, 42.70),
    "n4_ok": (4, "reason_ok", 1.66, 133.175),
    "n4_fail": (4, "reason_fail", 1.36, 58.12),
    "n5_ok": (5, "base_ok", 0.68, 99.30),
    "n5_fail": (5, "base_fail", 0.68, 34.30),
    "n6_ok": (6, "reason_ok", 0.68, 68.30),
}
FLOWS = [
    ("n0", "n1_ok"), ("n0", "n1_fail"),
    ("n1_fail", "n2_fail"), ("n1_fail", "n2_ok"),
    ("n2_fail", "n3_fail"), ("n2_fail", "n3_ok"),
    ("n3_fail", "n4_ok"), ("n3_fail", "n4_fail"),
    ("n4_fail", "n5_ok"), ("n4_fail", "n5_fail"),
    ("n5_fail", "n6_ok"),
]
# Label placement relative to each node (the start node has no label).
LABELS = {
    "n1_ok": "right", "n1_fail": "below",
    "n2_fail": "above", "n2_ok": "above",
    "n3_fail": "above", "n3_ok": "below",
    "n4_ok": "above", "n4_fail": "above",
    "n5_ok": "above", "n5_fail": "above",
    "n6_ok": "above",
}

N_STEPS = max(n[0] for n in NODES.values()) + 1
STEP_PT = AX_W / N_STEPS  # x-axis spans [-0.5, N_STEPS - 0.5]
HALF_W = NODE_W_PT / 2 / STEP_PT  # node half-width in data units


def height(pct):
    return max(pct * PT_PER_PCT, MIN_H)


def node_box(name):
    x, kind, pct, bottom = NODES[name]
    return x, bottom, bottom + height(pct), kind


def band(x0, y0_lo, y0_hi, x1, y1_lo, y1_hi):
    dx = (x1 - x0) * CURVE
    verts = [
        (x0, y0_lo), (x0 + dx, y0_lo), (x1 - dx, y1_lo), (x1, y1_lo),
        (x1, y1_hi), (x1 - dx, y1_hi), (x0 + dx, y0_hi), (x0, y0_hi), (x0, y0_lo),
    ]
    codes = [MPath.MOVETO] + [MPath.CURVE4] * 3 + [MPath.LINETO] + [MPath.CURVE4] * 3 + [MPath.CLOSEPOLY]
    return MPath(verts, codes)


def main(out):
    fig = plt.figure(figsize=(FIG_W / 72, FIG_H / 72))
    ax = fig.add_axes([AX_X0 / FIG_W, AX_Y0 / FIG_H, AX_W / FIG_W, AX_H / FIG_H])
    ax.set_xlim(-0.5, N_STEPS - 0.5)
    ax.set_ylim(0, AX_H)

    # Flows: stacked and centered on the source node, upper targets on top.
    outgoing = {}
    for src, dst in FLOWS:
        outgoing.setdefault(src, []).append(dst)
    for src, dsts in outgoing.items():
        sx, s_lo, s_hi, s_kind = node_box(src)
        dsts = sorted(dsts, key=lambda d: node_box(d)[1], reverse=True)
        total = sum(node_box(d)[2] - node_box(d)[1] for d in dsts)
        top = (s_lo + s_hi) / 2 + total / 2
        for dst in dsts:
            dx_, d_lo, d_hi, _ = node_box(dst)
            h = d_hi - d_lo
            path = band(sx + HALF_W, top - h, top, dx_ - HALF_W, d_lo, d_hi)
            ax.add_patch(PathPatch(path, facecolor=COLORS[s_kind], edgecolor="none", alpha=0.3))
            top -= h

    for name in NODES:
        x, lo, hi, kind = node_box(name)
        ax.add_patch(Rectangle((x - HALF_W, lo), 2 * HALF_W, hi - lo,
                               facecolor=COLORS[kind], edgecolor="none", alpha=0.95))

    num_font = dict(family="Arial", weight="bold", size=12)
    for name, where in LABELS.items():
        x, lo, hi, _ = node_box(name)
        text = f"{NODES[name][2]:.2f}"
        if where == "above":
            ax.annotate(text, (x, hi), xytext=(0, 1.5), textcoords="offset points",
                        ha="center", va="bottom", **num_font)
        elif where == "below":
            ax.annotate(text, (x, lo), xytext=(0, -2.5), textcoords="offset points",
                        ha="center", va="top", **num_font)
        else:
            ax.annotate(text, (x + HALF_W, (lo + hi) / 2), xytext=(5.6, 0),
                        textcoords="offset points", ha="left", va="center", **num_font)

    for side in ("left", "right", "top"):
        ax.spines[side].set_visible(False)
    ax.spines["bottom"].set_alpha(0.35)
    ax.set_yticks([])
    ax.set_xticks(range(N_STEPS))
    ax.tick_params(axis="x", labelsize=11)
    for t in ax.get_xticklabels():
        t.set_fontweight("bold")
    ax.set_xlabel("Transition index", fontsize=13, fontweight="bold", labelpad=3)

    handles = [Rectangle((0, 0), 1, 1, facecolor=COLORS[k], edgecolor="none", alpha=0.95) for k, _ in LEGEND]
    fig.legend(handles, [label for _, label in LEGEND], loc="upper center", ncol=4,
               bbox_to_anchor=(0.5, 1 - 7.0 / FIG_H), frameon=False, columnspacing=0.75,
               borderaxespad=0, prop=dict(weight="bold", size=9))

    fig.savefig(out)
    plt.close(fig)


if __name__ == "__main__":
    main(Path(__file__).with_name("iclflow.pdf"))
